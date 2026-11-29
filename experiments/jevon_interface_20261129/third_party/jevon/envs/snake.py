"""Snake environment with a survival-aware oracle.

NanoJev labels Snake with a purely local rule: avoid an immediate collision,
then minimise Manhattan distance to the current food.  That rule walks the
snake into pockets it cannot leave, which is why its recorded episodes stall in
the twenties.  The oracle here keeps the same one-step action interface but
scores each move by whether the snake can still reach its own tail afterwards
and how much free space the move leaves behind -- the standard strong heuristic
for Snake -- so the imitation target is worth imitating.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field
from typing import Optional

DIRECTIONS: dict[str, tuple[int, int]] = {
    "north": (-1, 0),
    "east": (0, 1),
    "south": (1, 0),
    "west": (0, -1),
}
ACTIONS: tuple[str, ...] = ("north", "east", "south", "west")
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}


@dataclass
class SnakeState:
    size: int
    body: list[tuple[int, int]]          # head first, tail last
    direction: str
    food: tuple[int, int]
    rng_state: int
    steps: int = 0
    eaten: int = 0
    alive: bool = True
    death: Optional[str] = None
    history: list[str] = field(default_factory=list)

    @property
    def head(self) -> tuple[int, int]:
        return self.body[0]

    def clone(self) -> "SnakeState":
        return SnakeState(self.size, list(self.body), self.direction, self.food,
                          self.rng_state, self.steps, self.eaten, self.alive,
                          self.death, list(self.history))

    def in_bounds(self, cell: tuple[int, int]) -> bool:
        return 0 <= cell[0] < self.size and 0 <= cell[1] < self.size

    def candidate_actions(self) -> list[str]:
        """Every non-reversing action. Fatal moves stay on the list on purpose."""
        if len(self.body) == 1:
            return list(ACTIONS)
        return [a for a in ACTIONS if a != OPPOSITE[self.direction]]

    def step(self, action: str) -> None:
        if not self.alive:
            return
        if len(self.body) > 1 and action == OPPOSITE[self.direction]:
            action = self.direction  # A reversal is not offered; treat it as "keep going".
        dr, dc = DIRECTIONS[action]
        head = (self.head[0] + dr, self.head[1] + dc)
        self.steps += 1
        self.direction = action
        self.history.append(action)
        if not self.in_bounds(head):
            self.alive, self.death = False, "wall"
            return
        eats = head == self.food
        # The tail vacates unless the snake eats, so entering it is legal.
        occupied = set(self.body if eats else self.body[:-1])
        if head in occupied:
            self.alive, self.death = False, "body"
            return
        self.body.insert(0, head)
        if eats:
            self.eaten += 1
            self._respawn_food()
        else:
            self.body.pop()

    def _next_random(self) -> int:
        # SplitMix64: reproducible, and the stream never enters the model's view.
        self.rng_state = (self.rng_state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.rng_state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

    def _respawn_food(self) -> None:
        occupied = set(self.body)
        empty = [(r, c) for r in range(self.size) for c in range(self.size)
                 if (r, c) not in occupied]
        if not empty:
            self.food = self.head          # Board is full; the episode is a win.
            return
        self.food = empty[self._next_random() % len(empty)]


def new_game(size: int = 12, seed: int = 0, length: int = 3) -> SnakeState:
    rng = random.Random(seed)
    mid = size // 2
    body = [(mid, mid - i) for i in range(length)]
    state = SnakeState(size=size, body=body, direction="east", food=(0, 0),
                       rng_state=(seed * 0x2545F4914F6CDD1D) & 0xFFFFFFFFFFFFFFFF)
    occupied = set(body)
    empty = [(r, c) for r in range(size) for c in range(size) if (r, c) not in occupied]
    state.food = empty[rng.randrange(len(empty))]
    return state


def random_state(size: int, length: int, rng: random.Random,
                 attempts: int = 8) -> SnakeState | None:
    """Build a valid snake of roughly ``length`` as a self-avoiding walk.

    Reaching cramped positions by playing the oracle takes thousands of steps
    per sample and still almost never produces them -- a good policy avoids
    them by construction. Sampling body shapes directly is cheap and covers the
    tight configurations where the survival questions actually carry signal.
    The walk prefers neighbours with fewer free neighbours (Warnsdorff's rule),
    which produces bodies that hug themselves rather than sprawl.
    """
    length = max(2, min(length, size * size - 2))
    for _ in range(attempts):
        start = (rng.randrange(size), rng.randrange(size))
        body = [start]
        occupied = {start}
        while len(body) < length:
            head = body[-1]
            options = []
            for dr, dc in DIRECTIONS.values():
                cell = (head[0] + dr, head[1] + dc)
                if not (0 <= cell[0] < size and 0 <= cell[1] < size):
                    continue
                if cell in occupied:
                    continue
                free = sum(
                    1 for dr2, dc2 in DIRECTIONS.values()
                    if 0 <= cell[0] + dr2 < size and 0 <= cell[1] + dc2 < size
                    and (cell[0] + dr2, cell[1] + dc2) not in occupied)
                options.append((free, cell))
            if not options:
                break
            fewest = min(o[0] for o in options)
            cell = rng.choice([c for f, c in options if f == fewest])
            body.append(cell)
            occupied.add(cell)
        if len(body) < max(2, length // 2):
            continue
        # The walk was grown tail-first, so reverse it to put the head at index 0.
        body.reverse()
        empty = [(r, c) for r in range(size) for c in range(size)
                 if (r, c) not in occupied]
        if not empty:
            continue
        head, neck = body[0], body[1]
        direction = next((name for name, (dr, dc) in DIRECTIONS.items()
                          if (neck[0] + dr, neck[1] + dc) == head), "east")
        return SnakeState(size=size, body=body, direction=direction,
                          food=rng.choice(empty),
                          rng_state=rng.randrange(1, 2 ** 63))
    return None


# --------------------------------------------------------------------------
# Oracle
# --------------------------------------------------------------------------

def _flood_fill(size: int, blocked: set[tuple[int, int]],
                source: tuple[int, int]) -> set[tuple[int, int]]:
    if source in blocked or not (0 <= source[0] < size and 0 <= source[1] < size):
        return set()
    seen = {source}
    queue = deque([source])
    while queue:
        cur = queue.popleft()
        for dr, dc in DIRECTIONS.values():
            nxt = (cur[0] + dr, cur[1] + dc)
            if (0 <= nxt[0] < size and 0 <= nxt[1] < size
                    and nxt not in blocked and nxt not in seen):
                seen.add(nxt)
                queue.append(nxt)
    return seen


def _bfs_len(size: int, blocked: set[tuple[int, int]], source: tuple[int, int],
             target: tuple[int, int]) -> int:
    if source == target:
        return 0
    dist = {source: 0}
    queue = deque([source])
    while queue:
        cur = queue.popleft()
        for dr, dc in DIRECTIONS.values():
            nxt = (cur[0] + dr, cur[1] + dc)
            if not (0 <= nxt[0] < size and 0 <= nxt[1] < size) or nxt in dist:
                continue
            if nxt in blocked and nxt != target:
                continue
            dist[nxt] = dist[cur] + 1
            if nxt == target:
                return dist[nxt]
            queue.append(nxt)
    return 10**9


def evaluate_action(state: SnakeState, action: str) -> dict:
    """Score one action without mutating ``state``.

    Returns immediate safety, the free area the new head can still reach, whether
    the tail stays reachable (the snake can always follow it out of a pocket),
    and the post-move path length to the food.
    """
    dr, dc = DIRECTIONS[action]
    head = (state.head[0] + dr, state.head[1] + dc)
    size = state.size
    if not state.in_bounds(head):
        return {"safe": False, "reason": "wall", "space": 0,
                "tail_reachable": False, "food_distance": 10**9, "eats": False}
    eats = head == state.food
    occupied = set(state.body if eats else state.body[:-1])
    if head in occupied:
        return {"safe": False, "reason": "body", "space": 0,
                "tail_reachable": False, "food_distance": 10**9, "eats": False}

    body_after = [head] + (state.body if eats else state.body[:-1])
    blocked = set(body_after)
    reachable = _flood_fill(size, blocked - {head}, head)
    tail = body_after[-1]
    # The tail vacates next tick, so treat it as passable when testing escape.
    tail_reachable = _bfs_len(size, blocked - {head, tail}, head, tail) < 10**9
    food_distance = (0 if eats else
                     _bfs_len(size, blocked - {head}, head, state.food))
    return {"safe": True, "reason": None, "space": len(reachable),
            "tail_reachable": tail_reachable, "food_distance": food_distance,
            "eats": eats, "length_after": len(body_after)}


def oracle_action_distribution(state: SnakeState) -> tuple[dict[str, float], dict]:
    """Uniform mass over the moves a strong player would consider.

    Preference order: survive this tick, keep the tail reachable, keep enough
    room for the whole body, then close on the food. Ties share mass evenly.
    """
    actions = state.candidate_actions()
    if not actions:
        return {}, {}
    scored = {a: evaluate_action(state, a) for a in actions}
    survivors = [a for a in actions if scored[a]["safe"]]
    if not survivors:
        return {a: 1.0 / len(actions) for a in actions}, scored

    pool = [a for a in survivors if scored[a]["tail_reachable"]] or survivors
    need = len(state.body) + 1
    roomy = [a for a in pool if scored[a]["space"] >= need]
    pool = roomy or pool

    reachable_food = [a for a in pool if scored[a]["food_distance"] < 10**9]
    if reachable_food:
        best = min(scored[a]["food_distance"] for a in reachable_food)
        winners = [a for a in reachable_food if scored[a]["food_distance"] == best]
    else:
        best = max(scored[a]["space"] for a in pool)
        winners = [a for a in pool if scored[a]["space"] == best]

    probs = {a: (1.0 / len(winners) if a in winners else 0.0) for a in actions}
    return probs, scored


# --------------------------------------------------------------------------
# Views
# --------------------------------------------------------------------------

def render_ascii(state: SnakeState) -> str:
    grid = [["." for _ in range(state.size)] for _ in range(state.size)]
    for idx, (r, c) in enumerate(state.body):
        grid[r][c] = "H" if idx == 0 else "o"
    fr, fc = state.food
    if grid[fr][fc] == ".":
        grid[fr][fc] = "*"
    rows = ["".join(row) for row in grid]
    return (
        f"Snake {state.size}x{state.size}. Coordinates are zero-based (row,column). "
        f"Head=({state.head[0]},{state.head[1]}), facing {state.direction}, "
        f"length={len(state.body)}, food=({fr},{fc}).\n"
        "H=head, o=body, *=food, .=empty. Move one cell north/east/south/west; "
        "reversing onto your own neck is not offered. Hitting a wall or your body ends the game.\n"
        + "\n".join(rows)
    )


def render_header(state: SnakeState) -> str:
    return (
        f"Snake {state.size}x{state.size}. Coordinates are zero-based (row,column). "
        f"Head=({state.head[0]},{state.head[1]}), facing {state.direction}, "
        f"length={len(state.body)}, food=({state.food[0]},{state.food[1]}). "
        "Move one cell north/east/south/west; reversing onto your own neck is not "
        "offered. Hitting a wall or your body ends the game."
    )


def question_profile(state: SnakeState) -> dict:
    actions = state.candidate_actions()
    probs, scored = oracle_action_distribution(state)
    questions: dict[str, dict] = {}
    targets: dict[str, dict] = {}

    if len(actions) >= 2:
        criteria, anchors = {}, {}
        for action in actions:
            dr, dc = DIRECTIONS[action]
            cell = (state.head[0] + dr, state.head[1] + dc)
            criteria[action] = f"Move {action} to ({cell[0]},{cell[1]})."
            anchors[action] = cell
        questions["action"] = {
            "type": "choice",
            "instructions": (
                "Choose the next move that keeps the snake alive and makes the most "
                "progress towards eating the food. Prefer moves that leave an escape "
                "route; equally good moves tie."
            ),
            "criteria": criteria,
            "anchors": anchors,
        }
        targets["action"] = {"probs": probs}

    for action in actions:
        dr, dc = DIRECTIONS[action]
        cell = (state.head[0] + dr, state.head[1] + dc)
        info = scored[action]
        questions[f"safe_{action}"] = {
            "type": "boolean",
            "instructions": (
                f"Moving {action} to ({cell[0]},{cell[1]}) does not immediately end the game."
            ),
            "anchors": {"true": cell},
        }
        targets[f"safe_{action}"] = {"probs": {"true": float(info["safe"]),
                                               "false": float(not info["safe"])}}
        questions[f"escape_{action}"] = {
            "type": "boolean",
            "instructions": (
                f"After moving {action} to ({cell[0]},{cell[1]}) the snake can still "
                "reach its own tail, so it is not sealed into a dead pocket."
            ),
            "anchors": {"true": cell},
        }
        ok = info["safe"] and info["tail_reachable"]
        targets[f"escape_{action}"] = {"probs": {"true": float(ok), "false": float(not ok)}}

    best_space = max((scored[a]["space"] for a in actions), default=0)
    questions["room"] = {
        "type": "score",
        "instructions": "How much open room does the snake still have to manoeuvre in?",
        "criteria": list(ROOM_LEVELS),
    }
    targets["room"] = {"level": room_level(best_space, len(state.body))}
    return {"questions": questions, "targets": targets}


ROOM_LEVELS: tuple[str, ...] = (
    "Trapped: less open room than the snake is long.",
    "Barely enough room to fit the snake; a dead end is likely.",
    "Limited room, under three times the snake's length.",
    "Comfortable room, several times the snake's length.",
    "Wide open, more than eight times the snake's length.",
)


def room_level(space: int, length: int) -> int:
    """Rate open room *relative to the snake's own length*.

    An absolute fraction of the board is the wrong scale: a short snake on a
    large board always scores the top level regardless of how it is placed,
    which collapses the label to a constant and teaches nothing. What actually
    decides whether the snake survives is how much room it has compared with
    the space its own body needs.
    """
    ratio = space / max(1, length)
    for index, bound in enumerate((1.0, 2.0, 3.0, 8.0)):
        if ratio <= bound:
            return index
    return len(ROOM_LEVELS) - 1
