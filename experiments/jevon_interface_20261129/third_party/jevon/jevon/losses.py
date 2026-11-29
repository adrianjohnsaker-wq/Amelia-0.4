"""Training objectives for calibrated decisions.

Cross-entropy against the oracle's full distribution is the main term: the
targets are genuine distributions (all shortest-path moves tie, all equally good
Snake moves tie), so matching them is matching the right answer *and* the right
uncertainty.  A Brier term is added because cross-entropy alone rewards
confident near-misses more than it should, and Brier is the proper score that
penalises overconfidence directly.

Question types arrive in very different quantities -- a maze state emits four
Boolean questions but only one choice -- so each type is reweighted to keep the
gameplay-relevant choice questions from being drowned out.
"""
from __future__ import annotations

from dataclasses import dataclass

import torch
import torch.nn.functional as F

from .modeling import TYPE_INDEX


@dataclass
class LossWeights:
    choice: float = 2.0
    boolean: float = 0.6
    score: float = 0.6
    brier: float = 0.5
    # Score levels are a graded scale, not unrelated categories: "within ten
    # moves" and "within twenty-five moves" are neighbours on one axis.  A
    # one-hot target says otherwise, so a near-miss earns exactly as much loss
    # as naming the opposite end of the scale, and with seven near-synonymous
    # levels the marginal mode becomes the easiest minimum -- measured, the
    # score head sat on the always-level-4 constant for a whole run while a
    # linear probe on the same features binned to 0.43 against its 0.34.  That
    # probe lands within one level 91% of the time, which is the shape the
    # target should have: mass decaying with distance along the scale.
    score_smoothing: float = 0.0
    entropy: float = 0.0          # optional confidence penalty


def _grade_score_targets(target, valid, types, tau):
    """Spread score-question mass over neighbouring levels.

    Candidate ``j`` of a score question *is* level ``j`` (the criteria arrive in
    order), so distance along the candidate axis is distance along the scale.
    The peak stays on the true level, which keeps every reported accuracy
    comparable with runs trained without this.
    """
    is_score = types.eq(TYPE_INDEX["score"])
    if not bool(is_score.any()):
        return target
    levels = torch.arange(target.shape[1], device=target.device).float()
    true = target.argmax(-1, keepdim=True).float()
    graded = torch.exp(-(levels.unsqueeze(0) - true).abs() / tau)
    graded = graded * valid.float()
    graded = graded / graded.sum(-1, keepdim=True).clamp(min=1e-9)
    return torch.where(is_score.unsqueeze(-1), graded, target)


def decision_loss(logits: torch.Tensor, batch: dict,
                  weights: LossWeights = LossWeights()) -> tuple[torch.Tensor, dict]:
    target = batch["target_probs"]
    valid = batch["candidate_valid"]
    types = batch["question_type"]
    if weights.score_smoothing > 0:
        target = _grade_score_targets(target, valid, types, weights.score_smoothing)

    log_probs = logits.float().log_softmax(-1)
    probs = log_probs.exp()
    ce = -(target * log_probs).sum(-1)
    brier = ((probs - target) ** 2 * valid).sum(-1)

    per_type = torch.tensor(
        [weights.choice, weights.boolean, weights.score], device=logits.device)
    w = per_type[types]
    # Normalise within the batch so a lopsided type mix cannot change the step size.
    w = w / w.mean().clamp(min=1e-6)

    loss = (w * (ce + weights.brier * brier)).mean()
    if weights.entropy:
        entropy = -(probs.clamp_min(1e-9).log() * probs * valid).sum(-1)
        loss = loss - weights.entropy * (w * entropy).mean()

    with torch.no_grad():
        picked = logits.argmax(-1)
        best = target.argmax(-1)
        # A tie counts as correct whenever the pick carries maximal target mass.
        hit = target.gather(1, picked.unsqueeze(1)).squeeze(1)
        top = target.max(-1).values
        correct = (hit >= top - 1e-6).float()
        stats = {
            "loss": loss.detach(),
            "ce": ce.mean().detach(),
            "brier": brier.mean().detach(),
            "acc": correct.mean().detach(),
            "acc_choice": _masked_mean(correct, types == TYPE_INDEX["choice"]),
            "acc_boolean": _masked_mean(correct, types == TYPE_INDEX["boolean"]),
            "acc_score": _masked_mean(correct, types == TYPE_INDEX["score"]),
            "tvd": _masked_mean(0.5 * (probs - target).abs().sum(-1),
                                torch.ones_like(types, dtype=torch.bool)),
        }
        del best
    return loss, stats


def _masked_mean(values: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    if mask.sum() == 0:
        return torch.tensor(float("nan"), device=values.device)
    return values[mask].mean().detach()


@torch.no_grad()
def calibration_bins(probs: torch.Tensor, correct: torch.Tensor,
                     bins: int = 10) -> dict:
    """Expected calibration error over equal-width confidence bins."""
    edges = torch.linspace(0, 1, bins + 1, device=probs.device)
    total, ece = probs.numel(), torch.zeros((), device=probs.device)
    rows = []
    for i in range(bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (probs > lo) & (probs <= hi) if i else (probs >= lo) & (probs <= hi)
        count = int(mask.sum())
        if not count:
            rows.append({"bin": [float(lo), float(hi)], "count": 0})
            continue
        conf, acc = probs[mask].mean(), correct[mask].float().mean()
        ece = ece + (count / total) * (conf - acc).abs()
        rows.append({"bin": [float(lo), float(hi)], "count": count,
                     "confidence": float(conf), "accuracy": float(acc)})
    return {"ece": float(ece), "bins": rows}


def squash_distance(dist: torch.Tensor, size: torch.Tensor,
                    mode: str = "log") -> torch.Tensor:
    """Map raw cell counts onto [0, 1].

    ``log`` gives near-uniform resolution per doubling, which is the right
    choice if you care about reading a distance off the field.  It is the wrong
    choice if you care about *descending* it: neighbouring cells then differ by
    ~1/d in target units, so contrast falls from 0.083 near the goal to 0.0098
    forty cells out -- an 8.5x collapse, measured on a trained checkpoint whose
    field MAE was 0.107, i.e. larger than the gap it had to resolve anywhere.

    ``linear`` spends resolution uniformly: every neighbouring pair differs by
    exactly 1/size^2 wherever it sits on the board.  Greedy descent has to win
    *every* comparison along a path, so the weakest link sets the solve rate,
    and a uniform target is the one that lifts the weakest link.

    Rescaling alone would change nothing -- it scales the head's error by the
    same factor -- so this is a change of shape, not of units.
    """
    area = size.to(dist.dtype).clamp(min=2.0) ** 2
    if mode == "linear":
        return dist.clamp(min=0.0) / area.view(-1, 1, 1)
    return torch.log1p(dist.clamp(min=0.0)) / torch.log1p(area).view(-1, 1, 1)


def _neighbours(x: torch.Tensor, fill: float) -> torch.Tensor:
    """The four 4-neighbourhood shifts of an ``(S, H, W)`` map, stacked on dim 0.

    Off-board cells are filled with ``fill`` so a neighbour past the border is
    rejected by the same comparison that rejects a wall, with no edge case.
    """
    pads = ((0, 0, 1, 0), (0, 0, 0, 1), (1, 0, 0, 0), (0, 1, 0, 0))
    crops = (lambda t: t[:, :-1, :], lambda t: t[:, 1:, :],
             lambda t: t[:, :, :-1], lambda t: t[:, :, 1:])
    return torch.stack([crop(F.pad(x, pad, value=fill))
                        for pad, crop in zip(pads, crops)], dim=0)


def descent_loss(dist_pred: torch.Tensor, dist_field: torch.Tensor,
                 passable: torch.Tensor, size: torch.Tensor,
                 margin_mult: float = 1.0) -> tuple:
    """Supervise the ordering a greedy controller reads, not just the values.

    Regressing each cell's distance is supervision on absolute values, but
    descent never uses an absolute value: it compares a cell's four neighbours
    and steps to the smallest.  Those two objectives come apart badly here.
    Measured on a trained checkpoint, the field's MAE was 0.107 while the gap
    between neighbouring target values was 0.0098 forty cells out -- the error
    was an order of magnitude larger than the quantity being compared, so the
    ordering was noise even where the values looked good.  The consequence is
    not a slightly worse route: 70-93% of cells descended into a spurious basin
    and cycled forever, which is what a solve rate of zero looks like up close.

    So state the requirement directly.  For every cell with a true downhill
    neighbour, the best predicted downhill neighbour must sit below every other
    passable neighbour by a margin, and anything less is a hinge penalty.  The
    margin is one true step (``margin_mult / area``), which asks the field to
    separate real neighbours by at least as much as the truth separates them.

    Returns ``(loss, ordered_fraction)`` where the second value is the share of
    cells whose argmin already points along a shortest path -- the training-time
    reading of the metric the controller's solve rate actually depends on.
    """
    inside = passable.squeeze(1) > 0.5                        # (S, H, W)
    # The goal itself has no step to get right, and unreachable cells have no
    # truth to compare against.
    here_ok = inside & (dist_field > 0)

    nb_true = _neighbours(dist_field, -1.0)
    nb_inside = _neighbours(inside.to(dist_pred.dtype), 0.0) > 0.5
    nb_pred = _neighbours(dist_pred, 0.0)

    valid = nb_inside & (nb_true >= 0)
    down = valid & nb_true.eq(dist_field.unsqueeze(0) - 1)
    other = valid & ~down

    big = torch.finfo(dist_pred.dtype).max
    down_min = torch.where(down, nb_pred, nb_pred.new_full((), big)).amin(dim=0)

    area = size.to(dist_pred.dtype).clamp(min=2.0) ** 2
    margin = (margin_mult / area).view(-1, 1, 1)

    rows = (here_ok & down.any(dim=0)).unsqueeze(0)
    penal = torch.relu(down_min.unsqueeze(0) + margin - nb_pred) * (other & rows)
    count = (other & rows).sum().clamp(min=1)

    with torch.no_grad():
        other_min = torch.where(other, nb_pred, nb_pred.new_full((), big)).amin(dim=0)
        # A cell is ordered when its best downhill neighbour beats every other
        # one.  Cells whose neighbours are all downhill are ordered by
        # construction -- any move is correct -- and the ``big`` fill makes that
        # fall out of the same comparison.
        ordered = ((down_min < other_min) & rows.squeeze(0)).sum()
        total = rows.sum().clamp(min=1)

    return penal.sum() / count, float(ordered / total)


def field_loss(pred: torch.Tensor, dist_field: torch.Tensor,
               passable: torch.Tensor, size: torch.Tensor,
               mode: str = "log", descent_weight: float = 0.0,
               descent_margin: float = 1.0) -> tuple:
    """Dense planner supervision.

    ``pred`` is (S, 2, H, W): channel 0 regresses the squashed distance to the
    target over reachable cells, channel 1 classifies reachability over every
    cell inside the board. Padding outside a board is excluded from both.
    """
    inside = passable.squeeze(1) > 0.5                      # (S, H, W)
    reachable = dist_field >= 0.0
    target = squash_distance(dist_field, size, mode)

    dist_pred = pred[:, 0]
    mask = reachable & inside
    count = mask.sum().clamp(min=1)
    dist_term = (torch.nn.functional.smooth_l1_loss(
        dist_pred, target, beta=0.05, reduction="none") * mask).sum() / count

    reach_term = (torch.nn.functional.binary_cross_entropy_with_logits(
        pred[:, 1], reachable.to(pred.dtype), reduction="none")
        * inside).sum() / inside.sum().clamp(min=1)

    with torch.no_grad():
        abs_err = ((dist_pred - target).abs() * mask).sum()
        sse = (((dist_pred - target) ** 2) * mask).sum()
        tsum = (target * mask).sum()
        tsq = ((target ** 2) * mask).sum()
        centred = (tsq - tsum ** 2 / count).clamp(min=1e-9)
        r2 = 1.0 - sse / centred
    total = dist_term + 0.3 * reach_term
    extra = {}
    if descent_weight > 0:
        order_term, ordered = descent_loss(dist_pred, dist_field, passable,
                                           size, descent_margin)
        total = total + descent_weight * order_term
        # Only reported when the term is on, so a caller that averages the
        # stats never has to average a placeholder.
        extra = {"field_order": float(order_term.detach()),
                 "field_ordered": ordered}

    return total, {
        **extra,
        "field": float(dist_term.detach()),
        # A penalty, so lower is better and 0 is perfect. Not to be read as
        # probe.py's `reach_rate`, which is a fraction of cells and where
        # higher is better -- these sit next to each other in a run directory
        # and mean opposite things by the same word.
        "field_reach": float(reach_term.detach()),
        "field_mae": float(abs_err / count), "field_r2": float(r2),
        # Raw sums so a caller spanning several batches can pool the statistic.
        # R^2 is a ratio of sums and is NOT averageable: one batch of boards
        # with little distance variance sends its own R^2 arbitrarily negative
        # and drags a mean with it, which is what made field_r2 look like it
        # was collapsing during training when the pooled value was fine.
        "_f_sse": float(sse), "_f_abs": float(abs_err), "_f_sum": float(tsum),
        "_f_sumsq": float(tsq), "_f_n": float(count)}
