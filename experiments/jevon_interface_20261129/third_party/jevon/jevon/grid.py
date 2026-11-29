"""One board representation shared by every game.

Maze and Snake look different on screen but pose the planner the same question:
propagate reachability out from a target cell, around obstacles, and report what
each neighbouring cell is worth.  Giving both games the same channel layout lets
a single set of planner weights serve both, so the propagation circuit learned
on mazes transfers to Snake's flood-fill and back.

Channel meanings are fixed:

===  ==========================================================
 0   ``free``    cell is enterable on the next tick
 1   ``blocked`` static obstacle (maze wall)
 2   ``focus``   the agent / snake head
 3   ``target``  the goal / the food
 4   ``body``    a dynamic obstacle that will move (snake body)
 5   ``tail``    the body cell that vacates first
 6   ``decay``   how soon a dynamic obstacle clears; maze: visited cells
 7   ``game``    constant plane, 0 for maze and 1 for snake
===  ==========================================================
"""
from __future__ import annotations

from collections import deque
from typing import Sequence

import torch

FREE_CHANNEL = 0

UNIFIED_CHANNELS: tuple[str, ...] = (
    "free", "blocked", "focus", "target", "body", "tail", "decay", "game",
)
NUM_CHANNELS = len(UNIFIED_CHANNELS)


def _empty(size: int) -> torch.Tensor:
    return torch.zeros(NUM_CHANNELS, size, size, dtype=torch.float32)


def encode_maze(state) -> tuple[torch.Tensor, tuple[int, int], tuple[int, int]]:
    """Returns ``(board, focus_cell, target_cell)`` for a :class:`MazeState`."""
    size = state.size
    board = _empty(size)
    wall_rows = torch.zeros(size, size, dtype=torch.bool)
    for r, c in state.walls:
        wall_rows[r, c] = True
    board[0] = (~wall_rows).float()
    board[1] = wall_rows.float()
    board[2, state.position[0], state.position[1]] = 1.0
    board[3, state.goal[0], state.goal[1]] = 1.0
    # `visited` is deliberately left empty, and filling it would not help. The
    # targets are BFS-optimal actions, and the optimal action from a cell is a
    # function of (walls, goal, cell) alone -- where the agent has already been
    # is conditionally independent of it. So under this supervision the channel
    # is noise by construction, and a perfectly fitted model would learn to
    # ignore it. Cycling is approximation error in the action head, not missing
    # memory, which is why the fix lives in the controller and the measured
    # lever is action accuracy. Leaving it empty also keeps the board constant
    # for the whole episode, which is what lets the planner field be cached.
    return board, state.position, state.goal


def encode_snake(state) -> tuple[torch.Tensor, tuple[int, int], tuple[int, int]]:
    """Returns ``(board, head_cell, food_cell)`` for a :class:`SnakeState`."""
    size = state.size
    board = _empty(size)
    board[0] = 1.0
    length = len(state.body)
    for index, (r, c) in enumerate(state.body):
        board[0, r, c] = 0.0
        board[4, r, c] = 1.0
        # Cells near the tail free up soonest; the planner needs that ordering
        # to tell a real dead end from one that unblocks in a few ticks.
        board[6, r, c] = 1.0 - index / max(length - 1, 1)
    head_r, head_c = state.head
    board[2, head_r, head_c] = 1.0
    tail_r, tail_c = state.body[-1]
    board[5, tail_r, tail_c] = 1.0
    board[0, tail_r, tail_c] = 1.0          # the tail vacates, so it is enterable
    food_r, food_c = state.food
    board[3, food_r, food_c] = 1.0
    board[7] = 1.0
    return board, state.head, state.food


def pad_boards(boards: Sequence[torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor,
                                                        torch.Tensor]:
    """Pad a ragged list of boards to a common size.

    Returns ``(boards, passable, sizes)``.  Padding is marked unpassable so a
    small board in a mixed batch cannot leak signal into the padded margin.
    """
    height = max(int(b.shape[1]) for b in boards)
    width = max(int(b.shape[2]) for b in boards)
    stacked = torch.zeros(len(boards), NUM_CHANNELS, height, width)
    passable = torch.zeros(len(boards), 1, height, width)
    sizes = torch.zeros(len(boards), dtype=torch.long)
    for i, board in enumerate(boards):
        h, w = board.shape[1], board.shape[2]
        stacked[i, :, :h, :w] = board
        passable[i, 0, :h, :w] = board[0]
        sizes[i] = max(h, w)
    return stacked, passable, sizes


def bfs_field(board: torch.Tensor, target: tuple[int, int]) -> torch.Tensor:
    """Shortest-path distance from ``target`` to every cell, in cells.

    Defined purely on the unified board the planner receives -- channel 0 is
    passability for both games -- so the supervision target is exactly the
    quantity the planner has the information to compute.  Unreachable and
    blocked cells are ``-1``.
    """
    free = board[FREE_CHANNEL] > 0.5
    height, width = free.shape
    dist = torch.full((height, width), -1.0)
    if not (0 <= target[0] < height and 0 <= target[1] < width):
        return dist
    queue = deque([target])
    dist[target[0], target[1]] = 0.0
    while queue:
        row, col = queue.popleft()
        step = dist[row, col] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = row + dr, col + dc
            if 0 <= nr < height and 0 <= nc < width and free[nr, nc] \
                    and dist[nr, nc] < 0:
                dist[nr, nc] = step
                queue.append((nr, nc))
    return dist


def pad_fields(fields: Sequence[torch.Tensor]) -> torch.Tensor:
    """Pad distance fields to a common shape with ``-1`` (= no supervision)."""
    height = max(f.shape[0] for f in fields)
    width = max(f.shape[1] for f in fields)
    out = torch.full((len(fields), height, width), -1.0)
    for index, field in enumerate(fields):
        out[index, : field.shape[0], : field.shape[1]] = field
    return out
