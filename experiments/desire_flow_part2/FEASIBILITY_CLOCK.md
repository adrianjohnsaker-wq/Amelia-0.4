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

## Pre-flight (seed 8300, 30 000 steps, soft gating ε = 0.25, info independent of gate dynamics)

| Quantity | K = 2 info | K = 10 info |
|---|---|---|
| I(info; clock \| zone), bits | 0.0007 | 0.0010 |
| M = I(info; next \| zone, clock), bits (plug-in, biased) | 0.044 | 0.009 |
| Self-transition rate | 0.23 | 0.22 |
| (zone, clock) strata / with n ≥ 50 | 34 / 4 | 14 / 4 |

Info is not absorbed by the clock (I ≈ 0), so that condition passes. The self-transition rate is below the 50% stall threshold.

## Structural finding (outranks the parameter decisions)

The walk is absorbed. Under the Orange topology:
- Zone 3 exits only to {3, 6}; zone 6 exits only to 3. The set {3, 6} is closed.
- In the pre-flight walk, zones 3 and 6 account for essentially all 30 000 steps; the other eight zones are visited a handful of times.
- The repository names this: `p316/DynamicNumogram.py`, `warp_open_gates`, "Break Warp terminality by target-swapping 3->6 and 4->1". Under that variant, zone 3 reaches zone 1 and the class is not closed.

Consequence: a single 10⁶-step walk on the Orange topology has about 4 strata, so the estimand is not identifiable. Run length cannot fix this.

## Options for the operator

1. **Per-item walks.** Each item is a walk of fixed length L from a random start zone, as in Part 1. Absorption cannot dominate within L steps. Report the absorption fraction as a diagnostic.
2. **Repository variant.** Use `warp_open_gates`, the repository's own terminality-breaking topology, as the substrate. Register it as a substrate variant.
3. **Reset.** Keep the Orange topology and reset the walk to a uniform zone every L steps. Register L.

Recommendation: option 1, because it matches the item semantics you have already accepted.
