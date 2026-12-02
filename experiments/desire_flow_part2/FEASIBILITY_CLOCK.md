# Part 2 — endogenous clock feasibility (design phase; not for inference)

Pinned source: `DynamicNumogram.py` (p316, byte-identical to `60bc57df`), `FullNumogram.py` (pinned).

Clock (option 1): gate g is open at step t iff activation flows from source to target, i.e. `act[src] > act[tgt]` after `evolve_trait_step`. The clock is a derived observable of the zone dynamics.

Single seed (8300), 3000 steps:

| Gating rule | Stalls (no open outgoing gate) | (zone, clock) strata | Strata where next zone varies |
|---|---|---|---|
| hard (closed gates weight 0) | 2 126 / 3 000 | 6 | 0 |
| soft, closed weight 0.10 | 1 712 / 3 000 | 16 | 5 |
| soft, closed weight 0.25 | 1 675 / 3 000 | 14 | 6 |

## Findings

1. **Degeneracy (condition 1).** Under hard gating, next zone is deterministic given (zone, clock), so M ≡ 0 by construction. The design as specified fails.
2. **Sparse strata.** The local clock (the open outgoing targets of the current zone) takes only 2–5 patterns per zone. A plug-in estimate of I(info; next | zone, clock) on this many strata is dominated by bias.
3. **Stalls are common.** Most steps have no open outgoing gate under the activation-flow rule.

## Decisions needed before registration

1. Gating rule: hard, or soft with a stated closed-gate weight ε.
2. Clock reduction: the full 29-gate clock is not usable for plug-in estimation. The local open-set is proposed. Confirm or propose another reduction.
3. Information: 10 classes gives sparse strata. Consider 2 or 3 classes.
4. Run length and stall rule (what happens on a stall).
