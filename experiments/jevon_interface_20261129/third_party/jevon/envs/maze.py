"""Maze environment: generators, BFS oracle, renderers, and question profiles.

Topologies and the ASCII rendering follow NanoJev's `scaled_maze.py` so that
numbers from the two projects can be placed side by side. Everything else --
the oracle targets and the structured grid view -- is new.

Coordinate convention is zero-based ``(row, col)`` with row 0 at the top.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field
from typing import Iterable, Sequence

DIRECTIONS: dict[str, tuple[int, int]] = {
    "north": (-1, 0),
    "east": (0, 1),
    "south": (1, 0),
    "west": (0, -1),
}
ACTIONS: tuple[str, ...] = ("north", "east", "south", "west")
TOPOLOGIES: tuple[str, ...] = ("corridor", "tree", "loops", "random_obstacle")


@dataclass
class MazeState:
    size: int
    walls: frozenset[tuple[int, int]]
    position: tuple[int, int]
    goal: tuple[int, int]
    topology: str = "tree"
    seed: int = 0
    # Set by the simulator, not by the model's view of the world.
    steps: int = 0
    collisions: int = 0
    visited: set[tuple[int, int]] = field(default_factory=set)

    def free(self, cell: tuple[int, int]) -> bool:
        row, col = cell
        return 0 <= row < self.size and 0 <= col < self.size and cell not in self.walls

    def legal_actions(self) -> list[str]:
        out = []
        for action in ACTIONS:
            dr, dc = DIRECTIONS[action]
            if self.free((self.position[0] + dr, self.position[1] + dc)):
                out.append(action)
        return out

    def step(self, action: str) -> bool:
        """Apply ``action``. Returns True when the agent actually moved."""
        dr, dc = DIRECTIONS[action]
        target = (self.position[0] + dr, self.position[1] + dc)
        self.steps += 1
        if self.free(target):
            self.position = target
            self.visited.add(target)
            return True
        self.collisions += 1
        return False

    def solved(self) -> bool:
        return self.position == self.goal

    def clone(self) -> "MazeState":
        return MazeState(self.size, self.walls, self.position, self.goal, self.topology,
                         self.seed, self.steps, self.collisions, set(self.visited))


# --------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------

def _carve_dfs(size: int, rng: random.Random, straight_bias: float) -> set[tuple[int, int]]:
    """Randomised DFS on the odd sublattice; returns the set of carved cells."""
    start = (1, 1)
    opened = {start}
    stack = [(start, None)]
    while stack:
        cell, incoming = stack[-1]
        options = []
        for action in ACTIONS:
            dr, dc = DIRECTIONS[action]
            nxt = (cell[0] + 2 * dr, cell[1] + 2 * dc)
            if 1 <= nxt[0] < size - 1 and 1 <= nxt[1] < size - 1 and nxt not in opened:
                options.append((action, nxt))
        if not options:
            stack.pop()
            continue
        # Straight bias keeps corridors long, which makes the planning horizon deep.
        weights = [straight_bias if action == incoming else 1.0 for action, _ in options]
        action, nxt = rng.choices(options, weights=weights, k=1)[0]
        dr, dc = DIRECTIONS[action]
        opened.add((cell[0] + dr, cell[1] + dc))
        opened.add(nxt)
        stack.append((nxt, action))
    return opened


def _largest_component(size: int, free: set[tuple[int, int]]) -> set[tuple[int, int]]:
    seen: set[tuple[int, int]] = set()
    best: set[tuple[int, int]] = set()
    for cell in free:
        if cell in seen:
            continue
        queue, comp = deque([cell]), set()
        seen.add(cell)
        while queue:
            cur = queue.popleft()
            comp.add(cur)
            for dr, dc in DIRECTIONS.values():
                nxt = (cur[0] + dr, cur[1] + dc)
                if nxt in free and nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        if len(comp) > len(best):
            best = comp
    return best


def generate_maze(size: int, topology: str, seed: int) -> MazeState:
    """Build a solvable maze of the given size and topology."""
    if topology not in TOPOLOGIES:
        raise ValueError(f"unknown topology {topology!r}")
    if size < 5:
        raise ValueError("size must be at least 5")
    # TOPOLOGIES.index, not hash(topology): str.__hash__ is salted per process
    # unless PYTHONHASHSEED is pinned, so hashing the name here handed every
    # process a different maze for the same (size, topology, seed). Training
    # merely resampled, but probe.py and play.py both regenerate their boards,
    # which made their numbers incomparable between runs and unreproducible for
    # anyone cloning the repository.
    base = (seed * 1_000_003) ^ (size * 7919) ^ (TOPOLOGIES.index(topology) * 65_537)

    # Retry rather than raise. random_obstacle draws its density before it
    # knows whether the result percolates, so a small fraction of seeds leave
    # a largest component too small to use. That used to raise, and since
    # nothing up the stack caught it, one unlucky draw killed a training run
    # hours in -- which is how this was found. Thinning the density on each
    # attempt makes the retry converge instead of resampling the same tail
    # forever, and attempt 0 is byte-identical to the previous behaviour, so
    # only the seeds that already failed move.
    free: set[tuple[int, int]] = set()
    for attempt in range(8):
        rng = random.Random(base ^ (attempt * 2_654_435_761))
        if topology == "random_obstacle":
            density = rng.uniform(0.22, 0.32) * (0.7 ** attempt)
            free = {
                (r, c)
                for r in range(1, size - 1)
                for c in range(1, size - 1)
                if rng.random() > density
            }
            free = _largest_component(size, free)
        else:
            straight = {"corridor": 6.0, "tree": 1.0, "loops": 1.5}[topology]
            free = _carve_dfs(size, rng, straight)
            if topology == "loops":
                # Knock out extra walls to introduce cycles (multiple shortest paths).
                candidates = [
                    (r, c)
                    for r in range(1, size - 1)
                    for c in range(1, size - 1)
                    if (r, c) not in free
                    and sum((r + dr, c + dc) in free for dr, dc in DIRECTIONS.values()) >= 2
                ]
                rng.shuffle(candidates)
                for cell in candidates[: max(1, len(candidates) // 6)]:
                    free.add(cell)
            free = _largest_component(size, free)
        if len(free) >= 4:
            break
    else:
        # Unreachable for size >= 5: by attempt 7 the density is under 2%.
        raise RuntimeError(f"degenerate maze: {topology} size={size} seed={seed}")
    walls = frozenset(
        (r, c) for r in range(size) for c in range(size) if (r, c) not in free
    )

    # Pick a start/goal pair that is far apart so the task needs real planning.
    cells = sorted(free)
    anchor = rng.choice(cells)
    far = bfs_distances(size, walls, anchor)
    start = max((c for c in cells if far[c] < 10**8), key=lambda c: far[c])
    dist = bfs_distances(size, walls, start)
    reachable = [c for c in cells if dist[c] < 10**8 and c != start]
    goal = max(reachable, key=lambda c: dist[c])
    return MazeState(size, walls, start, goal, topology, seed, visited={start})


# --------------------------------------------------------------------------
# Oracle
# --------------------------------------------------------------------------

UNREACHABLE = 10**9


def bfs_distances(size: int, walls: Iterable[tuple[int, int]],
                  source: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Shortest-path distance in cells from ``source`` to every free cell."""
    wallset = walls if isinstance(walls, (set, frozenset)) else set(walls)
    dist = {source: 0}
    queue = deque([source])
    while queue:
        cur = queue.popleft()
        for dr, dc in DIRECTIONS.values():
            nxt = (cur[0] + dr, cur[1] + dc)
            if not (0 <= nxt[0] < size and 0 <= nxt[1] < size):
                continue
            if nxt in wallset or nxt in dist:
                continue
            dist[nxt] = dist[cur] + 1
            queue.append(nxt)
    out: dict[tuple[int, int], int] = {}
    for r in range(size):
        for c in range(size):
            out[(r, c)] = dist.get((r, c), UNREACHABLE)
    return out


def optimal_action_distribution(state: MazeState) -> dict[str, float]:
    """Uniform mass over every legal move that lies on *a* shortest path.

    When the goal is unreachable all legal moves tie, matching NanoJev's stated
    contract, so the two label sets describe the same target concept.
    """
    actions = state.legal_actions()
    if not actions:
        return {}
    dist = bfs_distances(state.size, state.walls, state.goal)
    scored = []
    for action in actions:
        dr, dc = DIRECTIONS[action]
        nxt = (state.position[0] + dr, state.position[1] + dc)
        scored.append((action, dist[nxt]))
    best = min(value for _, value in scored)
    if best >= UNREACHABLE:
        return {action: 1.0 / len(actions) for action in actions}
    winners = [action for action, value in scored if value == best]
    return {action: (1.0 / len(winners) if action in winners else 0.0) for action in actions}


DISTANCE_LEVELS: tuple[str, ...] = (
    "The goal is on this cell already.",
    "The goal is within two moves.",
    "The goal is within five moves.",
    "The goal is within ten moves.",
    "The goal is within twenty-five moves.",
    "The goal is within sixty moves.",
    "The goal is more than sixty moves away or cannot be reached.",
)
_LEVEL_BOUNDS = (0, 2, 5, 10, 25, 60)


def distance_level(steps: int) -> int:
    for index, bound in enumerate(_LEVEL_BOUNDS):
        if steps <= bound:
            return index
    return len(DISTANCE_LEVELS) - 1


# --------------------------------------------------------------------------
# Views
# --------------------------------------------------------------------------

def render_ascii(state: MazeState) -> str:
    """NanoJev-compatible full-board ASCII rendering (no cropping)."""
    rows = []
    for row in range(state.size):
        line = []
        for col in range(state.size):
            cell = (row, col)
            char = "#" if cell in state.walls else "."
            if cell == state.goal:
                char = "G"
            if cell == state.position:
                char = "@" if state.position == state.goal else "A"
            line.append(char)
        rows.append("".join(line))
    return (
        f"Maze {state.size}x{state.size}. Coordinates are zero-based (row,column). "
        f"Agent=({state.position[0]},{state.position[1]}), "
        f"goal=({state.goal[0]},{state.goal[1]}).\n"
        "#=wall, .=free, A=agent, G=goal, @=agent at goal. "
        "Move one cell north/east/south/west; no diagonals or wraparound. "
        "Stop on the goal.\n" + "\n".join(rows)
    )


def render_header(state: MazeState) -> str:
    """The text a grid-aware model sees: framing only, no flattened board."""
    return (
        f"Maze {state.size}x{state.size}. Coordinates are zero-based (row,column). "
        f"Agent=({state.position[0]},{state.position[1]}), "
        f"goal=({state.goal[0]},{state.goal[1]}). Topology={state.topology}. "
        "Move one cell north/east/south/west; no diagonals or wraparound. "
        "Stop on the goal."
    )


# --------------------------------------------------------------------------
# Question profiles (the Jev decision contract)
# --------------------------------------------------------------------------

def question_profile(state: MazeState, *, include_planning: bool = True) -> dict:
    """Build the question map plus oracle targets for one maze state."""
    actions = state.legal_actions()
    dist_from_goal = bfs_distances(state.size, state.walls, state.goal)
    questions: dict[str, dict] = {}
    targets: dict[str, dict] = {}

    if len(actions) >= 2:
        criteria, anchors = {}, {}
        for action in actions:
            dr, dc = DIRECTIONS[action]
            cell = (state.position[0] + dr, state.position[1] + dc)
            criteria[action] = f"Move {action} to ({cell[0]},{cell[1]})."
            anchors[action] = cell
        questions["action"] = {
            "type": "choice",
            "instructions": (
                "Choose a legal next move on a shortest path to the goal. "
                "All equally short next moves tie; if the goal is unreachable, "
                "all legal moves tie."
            ),
            "criteria": criteria,
            "anchors": anchors,
        }
        targets["action"] = {"probs": optimal_action_distribution(state)}

    for action in ACTIONS:
        dr, dc = DIRECTIONS[action]
        cell = (state.position[0] + dr, state.position[1] + dc)
        questions[f"clear_{action}"] = {
            "type": "boolean",
            "instructions": (
                f"Moving {action} from ({state.position[0]},{state.position[1]}) "
                f"reaches ({cell[0]},{cell[1]}), which is inside the maze and not a wall."
            ),
            "anchors": {"true": cell},
        }
        targets[f"clear_{action}"] = {"probs": {"true": float(state.free(cell)),
                                                "false": float(not state.free(cell))}}

    if include_planning:
        steps = dist_from_goal[state.position]
        questions["distance"] = {
            "type": "score",
            "instructions": "How far is the goal from the agent's current cell?",
            "criteria": list(DISTANCE_LEVELS),
        }
        level = distance_level(steps if steps < UNREACHABLE else UNREACHABLE)
        targets["distance"] = {"level": level, "steps": min(steps, 9999)}

        questions["solvable"] = {
            "type": "boolean",
            "instructions": "A path of open cells connects the agent to the goal.",
        }
        reachable = dist_from_goal[state.position] < UNREACHABLE
        targets["solvable"] = {"probs": {"true": float(reachable),
                                         "false": float(not reachable)}}
    return {"questions": questions, "targets": targets}
