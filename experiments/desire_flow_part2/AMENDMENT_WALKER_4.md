# Amendment 4 to REGISTRATION_WALKER.md — residual-clock estimand, exact-step conditioning

Sealed before any run of this estimand. Supersedes the cell definition in Amendment 3 (`AMENDMENT_WALKER_3.md`, `7406b2a5`). Amendment 3 is not run, and its gate outcome is recorded in `RESIDUAL_GATE_CHECK_N400K.md` (`e3c174ec`).

## Why the cell changes

Amendment 3 conditioned on zone × 4 elapsed-time bins × visit bin. Diagnostic on the 40 000-item subset (sizes and entropies, plug-in, bits):

| Conditioning | H(clock \| conditioning) |
|---|---|
| zone | 2.29 |
| zone × 4 time bins (Amendment 3) | 1.33 |
| zone × 2 time bins × visit bin (2 levels) | 1.85 |
| zone × exact step × visit bin (3 levels) | **0.38** |

Coarse time bins leave the clock largely unexplained by the conditioning. They therefore leave the time confound in place. Amendment 3 also failed its gate at N = 400 000. Conditioning on the exact step absorbs the time dependence, and the residual is the walk-driven part of the clock.

## Time within the item

"Time within the zone" is read here as the **step index t within the item**, counted from 0 at the item's first zone. A dwell-time variant (steps spent in the current zone run) is **not** registered here. It would be a separate amendment.

## Visit count

pv = number of earlier rows in the same item that were in the same zone as the current row. vbin = min(pv, 2).

## Cell and estimand

- **Cell:** (zone, t, vbin), with zone ∈ {0,…,9}, t ∈ {0,…,29}, vbin ∈ {0,1,2}. At most 900 cells.
- **Estimand:** M* = I(info; next | cell, clock), plug-in, bits.
- **Interaction:** I* = M*_obs − M*_A − M*_B + M*_C, with
  - A: clock shuffled **within cell** (time and visit structure preserved),
  - B: information shuffled across items,
  - C: both.
- **Null:** R = 1 000 replicates, each with a fresh within-cell reference clock, as in Amendment 3.
- **Decision:** two-sided empirical p; detection when p < 0.05 and the observed I* lies outside the 2.5–97.5% null interval. Unchanged from Amendment 3.

## Stratum gate and pooling (registered before the count)

1. Within each cell, clock states with fewer than 50 transition rows are pooled into code 1023.
2. If the pooled group still has fewer than 50 rows, **all rows of that cell are excluded** from M*. Exclusion is recorded per cell.
3. **Gate:** the excluded rows must total ≤ 1% of all rows. Otherwise the residual estimand is **not gated** and is reported as not resolvable.

Rows are transitions, as in Amendment 3. Rows are at least the number of distinct items, so the count is no stricter than an item count.

## Validity

As in Amendment 3: the residual estimand is interpretable only if the gate-blind control (κ = 0, amplitude 1.0) is **not** detected under it. A control detection makes the sensitivity result invalid. A failed gate is reported as not resolvable, not as a null.

## Data

The primary is κ = 1, amplitude 1.0, and the control κ = 0, amplitude 1.0, on the N = 400 000 chunks in `sbig/` (s1 and s0). Nothing else changes in the items or generation.

## Disclosure

- Before this amendment was written, the residual estimand under Amendment 3's cell had been run on the 40 000-item subset. Those results are in `RESIDUAL_GATE_CHECK_N400K.md`.
- The entropy table above was computed on the same 40 000-item subset (chunks 300000–330000), before this amendment was sealed. The exact-step cells are chosen on that basis. The full-N gate was not computed before sealing.
- The exact-step cell was chosen after the coarse-cell failure. That is a design change made after an observed gate failure, and it is labelled as such here.
