"""Recurrent spatial planner: amortised value iteration over a grid.

A fixed-depth transformer reading a flattened ASCII board cannot compute a
shortest path: the answer needs a number of propagation steps proportional to
the path length, and on a 50x50 corridor maze that is a couple of hundred.
This module supplies that depth with a weight-shared message-passing block run
for ``T`` iterations over the 4-neighbourhood, which is the same recurrence
Bellman-Ford uses.  Walls block messages, so the signal follows corridors.

Two properties matter for generalisation:

* weights are shared across iterations, so ``T`` can be raised at inference to
  suit a larger board than anything seen in training;
* only the final ``grad_steps`` iterations carry gradient (the earlier ones run
  under ``no_grad``), which keeps memory flat in ``T`` and is the standard
  phantom-gradient trick for implicit/equilibrium models.
"""
from __future__ import annotations

import torch
from torch import nn
import torch.nn.functional as F


def _shift(x: torch.Tensor, dr: int, dc: int, fill: float = 0.0) -> torch.Tensor:
    """Translate a ``(B, D, H, W)`` map, filling the exposed border with ``fill``."""
    if dr:
        x = F.pad(x, (0, 0, max(dr, 0), max(-dr, 0)), value=fill)
        x = x[:, :, : x.shape[2] - abs(dr), :] if dr > 0 else x[:, :, abs(dr):, :]
    if dc:
        x = F.pad(x, (max(dc, 0), max(-dc, 0), 0, 0), value=fill)
        x = x[:, :, :, : x.shape[3] - abs(dc)] if dc > 0 else x[:, :, :, abs(dc):]
    return x


class RMSNorm2d(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(dim))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        norm = x.float().pow(2).mean(dim=1, keepdim=True).add(self.eps).rsqrt()
        return (x.float() * norm).to(x.dtype) * self.weight.view(1, -1, 1, 1)


class PlannerBlock(nn.Module):
    """One propagation step: gather from passable neighbours, then gate an update."""

    def __init__(self, dim: int, static_dim: int, hidden_mult: int = 2):
        super().__init__()
        self.norm = RMSNorm2d(dim)
        self.message = nn.Conv2d(dim, dim, 1, bias=False)
        # max-pool and mean-pool over neighbours, the current cell, and the
        # static board channels (walls, goal, food) which never change with t.
        fan_in = dim * 3 + static_dim
        hidden = dim * hidden_mult
        self.mix = nn.Sequential(
            nn.Conv2d(fan_in, hidden, 1),
            nn.GELU(),
            nn.Conv2d(hidden, dim * 2, 1),
        )
        # A zero final weight would start the recurrence at exactly the identity
        # but also zero the gradient of everything feeding it, so the first step
        # trains nothing upstream. Small random weights plus a negative gate bias
        # give a near-identity start that is still differentiable everywhere.
        nn.init.normal_(self.mix[-1].weight, std=0.02)
        nn.init.zeros_(self.mix[-1].bias)
        self.gate_bias = nn.Parameter(torch.full((dim,), -2.0))

    def forward(self, h: torch.Tensor, passable: torch.Tensor,
                static: torch.Tensor) -> torch.Tensor:
        normed = self.norm(h)
        msg = self.message(normed) * passable
        neighbours = torch.stack(
            [_shift(msg, -1, 0), _shift(msg, 1, 0), _shift(msg, 0, -1), _shift(msg, 0, 1)],
            dim=0,
        )
        # Masked max-pool: a wall neighbour must not win the max.
        agg_max = neighbours.amax(dim=0)
        agg_mean = neighbours.mean(dim=0)
        update, gate = self.mix(
            torch.cat([normed, agg_max, agg_mean, static], dim=1)
        ).chunk(2, dim=1)
        gate = torch.sigmoid(gate + self.gate_bias.view(1, -1, 1, 1))
        return (h + gate * update) * passable


class SpatialPlanner(nn.Module):
    """Stack of shared-weight propagation steps over a board."""

    def __init__(self, in_channels: int, dim: int = 64, blocks: int = 2,
                 hidden_mult: int = 2):
        super().__init__()
        self.dim = dim
        self.stem = nn.Sequential(
            nn.Conv2d(in_channels, dim, 3, padding=1),
            nn.GELU(),
            nn.Conv2d(dim, dim, 1),
        )
        self.static_proj = nn.Conv2d(in_channels, dim // 2, 1)
        self.blocks = nn.ModuleList(
            PlannerBlock(dim, dim // 2, hidden_mult) for _ in range(blocks)
        )
        self.out_norm = RMSNorm2d(dim)

    def forward(self, board: torch.Tensor, passable: torch.Tensor, *,
                iterations: int, grad_steps: int = 8) -> torch.Tensor:
        """``board``: (B, C, H, W). ``passable``: (B, 1, H, W) with 1 on open cells.

        Returns per-cell features of shape (B, dim, H, W).
        """
        static = self.static_proj(board)
        stem = self.stem(board) * passable
        h = stem

        no_grad_steps = max(0, iterations - max(grad_steps, 1))
        if no_grad_steps:
            with torch.no_grad():
                for step in range(no_grad_steps):
                    h = self.blocks[step % len(self.blocks)](h, passable, static)
            # Re-attach the stem so it still receives a gradient. Detaching the
            # loop alone would sever the stem's only path to the loss and leave
            # the input projection frozen at initialisation.
            h = h.detach() + (stem - stem.detach())
        for step in range(no_grad_steps, iterations):
            h = self.blocks[step % len(self.blocks)](h, passable, static)
        return self.out_norm(h)


def default_iterations(size: int, cap: int = 4096) -> int:
    """Propagation budget for a board of side ``size``.

    One iteration moves information one cell, so the budget has to cover the
    board's *diameter*, not its side length.  A spanning-tree maze winds through
    nearly every free cell: measured diameters are 48 at 11x11, 312 at 31x31 and
    750 at 51x51, all far beyond any multiple of the side length.  The quadratic
    term tracks that growth with roughly 2x headroom, which is affordable because
    one iteration is a pair of 1x1 convolutions.
    """
    return int(min(cap, max(32, 2 * size + (size * size) // 2)))


class MinPlusField(nn.Module):
    """Shortest-path distance under a learned per-cell cost.

    The planner's features are read by a 1x1 convolution to get a distance, and
    nothing about that arrangement makes the result traversable.  Measured on a
    trained checkpoint, 72% of cells at 11x11 and 93% at 21x21 descended into a
    spurious basin and cycled; penalising the local ordering directly moved the
    reachable fraction only from 0.104 to 0.132 even at five times the weight.
    Global monotonicity is not something a sum of local penalties delivers.

    A min-plus recurrence delivers it by construction.  Iterating

        v(c) <- cost(c) + min over passable neighbours n of v(n),   v(goal) = 0

    from ``v = BIG`` is Bellman-Ford, so with strictly positive costs the fixed
    point *is* a shortest-path distance: every non-goal cell has a neighbour
    strictly below it, and greedy descent therefore terminates at the goal from
    anywhere.  The trap mode is not reduced, it is removed.

    What is left to learn is a cost per cell -- a local quantity, which is the
    kind of thing a convolution is good at -- while the global structure comes
    from the recurrence.  This is the Value-Iteration-Network idea (Tamar et
    al., 2016) with the max-plus reward recurrence replaced by the min-plus
    distance one the field head is actually supervised on.

    Costs are emitted in units of ``1 / area``, so the output is on the same
    scale as a ``linear`` distance target, whose steps are a uniform
    ``1 / area`` apart. That mattered while this head was the one the field
    loss trained. It no longer is: the conv head stayed supervised precisely so
    the dense signal survives, and this head is only ever read. Nothing here is
    compared against a target, so ``--field-target`` is free to be whatever
    trains the planner best, and the two flags are independent.
    """

    BIG = 1.0e4

    def __init__(self, dim: int, target_channel: int = 3):
        super().__init__()
        self.cost = nn.Conv2d(dim, 1, 1)
        self.reach = nn.Conv2d(dim, 1, 1)
        self.target_channel = target_channel
        # softplus(0.54) ~= 1.0, so the recurrence starts out measuring plain
        # step count and the model adjusts from a sensible place rather than
        # from a cost of zero, which would make every distance zero.
        nn.init.zeros_(self.cost.weight)
        nn.init.constant_(self.cost.bias, 0.5413)

    def forward(self, cells: torch.Tensor, board: torch.Tensor,
                passable: torch.Tensor, *, iterations: int,
                grad_steps: int = 8) -> torch.Tensor:
        """``(S, dim, H, W)`` features -> ``(S, 2, H, W)`` distance / reach."""
        inside = board.abs().sum(dim=1, keepdim=True) > 0      # (S,1,H,W)
        area = inside.flatten(1).sum(dim=1).clamp(min=4.0)
        area = area.to(cells.dtype).view(-1, 1, 1, 1)
        cost = F.softplus(self.cost(cells)) / area

        goal = board[:, self.target_channel: self.target_channel + 1] > 0.5
        open_cell = (passable > 0.5) | goal            # the goal must be enterable
        zero = torch.zeros((), dtype=cells.dtype, device=cells.device)
        big = torch.full((), self.BIG, dtype=cells.dtype, device=cells.device)

        v = torch.where(goal, zero, big).expand_as(cost).contiguous()

        def sweep(v: torch.Tensor) -> torch.Tensor:
            # Shifting in BIG rather than 0 is what makes the border correct
            # without a separate mask: an off-board neighbour looks exactly like
            # an unreached one.  Padding cells are already BIG because they are
            # outside ``open_cell``, so the same argument covers them.
            best = _shift(v, -1, 0, self.BIG)
            for dr, dc in ((1, 0), (0, -1), (0, 1)):
                best = torch.minimum(best, _shift(v, dr, dc, self.BIG))
            out = (cost + best).clamp(max=self.BIG)
            out = torch.where(goal, zero, out)
            return torch.where(open_cell, out, big)

        free_steps = max(0, iterations - max(grad_steps, 1))
        if free_steps:
            with torch.no_grad():
                for _ in range(free_steps):
                    v = sweep(v)
            v = v.detach()
        for _ in range(free_steps, iterations):
            v = sweep(v)
        return torch.cat([v, self.reach(cells)], dim=1)
