# Register 6 result: break-point test for the transition region in (0, 0.25]

Registration: `REGISTER_6_BREAKPOINT.md` (sealed in `be30cde4`). Analyser: `analyze_register6.py` (smoke-tested before the seal). Data: `register6_10210-11009.jsonl` (800 seeds × 8 cells = 6400 rows, complete, no duplicates). Output: `register6_analysis_10210-11009.txt`.

## Registered verdict

**SHARP** under the registered rule: the 95% bootstrap CI for the half-rise point β₅₀ ends at 0.0469, which is at or below the 0.05 threshold.

| Quantity | Estimate | 95% bootstrap CI | Rule |
|---|---|---|---|
| Primary β₅₀ (half-rise point) | 0.0322 | [0.0186, 0.0469] | SHARP if upper ≤ 0.05 |
| Secondary F(0.02) (fraction of rise at β = 0.02) | 0.361 | [0.186, 0.537] | descriptive |
| Secondary β₉₀ (90%-rise point) | 0.0879 | [0.0494, 0.1381] | descriptive |

The β₅₀ CI was defined in all 10 000 bootstrap draws. The β₉₀ CI was defined in 9 884 of 10 000 draws; the remainder had no 90% crossing on the grid.

## Mean novel viable per event along the path

| β | 0 | 0.02 | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 1 (plateau) |
|---|---|---|---|---|---|---|---|---|
| nvp | 0.00400 | 0.00417 | 0.00434 | 0.00446 | 0.00452 | 0.00449 | 0.00443 | 0.00448 |
| F(β) | 0 | 0.361 | 0.703 | 0.963 | 1.092 | 1.024 | 0.907 | — |

F(β) = (m_β − m₀)/(m₁ − m₀), using pooled means. The plateau reference is the mean at β = 1.

## What the verdict does and does not show

**Shows.** On this registered path, half of the novelty rise is complete between β = 0.02 and β = 0.05. By β = 0.10, the rise is 96% complete (F = 0.963). The response is steep at the grid's resolution. Its location is bounded: it does not lie below 0.02, and it does not lie beyond 0.05.

**Does not show a discontinuity.** F(0.02) = 0.36, with a CI of [0.19, 0.54]. The response is therefore partial at the first grid point. The data are compatible with a steep continuous rise across (0.02, 0.05). They are also compatible with a jump at some point inside that interval. The grid cannot distinguish these, and the registration did not test a discontinuity. The verdict should therefore be stated as sharp at the stated resolution, not as a discontinuity or a phase transition.

**The plateau is not exactly flat.** F exceeds 1 at β = 0.15 and 0.20, and falls to 0.91 at β = 0.25. The plateau reference (β = 1, mean 0.00448) is slightly below the local means at 0.15 (0.00452). The differences are of the order of the standard error (about 0.00005 per cell mean), so the plateau is flat within noise. The half-rise point is defined by the first crossing and is not affected. The F(β) values above 1 should not be read as overshoot.

**Viability falls in the first step.** Mean viable per event drops from 0.518 at β = 0 to 0.472 at β = 0.02, to 0.460 at β = 0.05, and then stays between 0.455 and 0.459 to β = 1. The viability drop is therefore almost entirely in the first two grid points. It is reported with the novelty result, not separately from it.

## The β axis and the realised change

β is the nominal attempt fraction on the swap stream. The realised change is what the topology has actually become. On seeds 10210–11009:

| β | accepted swaps (mean) | canonical non-loop edges changed (mean) |
|---|---|---|
| 0.02 | 3.7 | 0.235 |
| 0.05 | 9.2 | 0.423 |
| 0.10 | 18.4 | 0.534 |
| 0.15 | 27.6 | 0.565 |
| 0.20 | 36.9 | 0.579 |
| 0.25 | 46.1 | 0.577 |

These match the structural figures in the registration, which came from seeds 8810–9209, to within 0.01. Linear interpolation between β = 0.02 and 0.05 places the half-rise point at about 0.31 of canonical non-loop edges changed. This figure is derived from the table and was not registered as a test. The sharp verdict is therefore best described as a rise over roughly a third of the realised rewiring, not a rise at a fixed β. Most of the realised change occurs by β ≈ 0.10.

## Limits

- The verdict is at the grid resolution. A rise between β = 0.02 and 0.05 is resolved. Finer structure inside that interval is not.
- One nested path per seed. The location depends on the path's construction (the attempt count and its nested prefix), and other paths between the topologies are not tested.
- The outcome is novelty. The viability drop in the first step is reported descriptively and was not tested.
- The CI's upper bound (0.0469) is close to the threshold (0.05). A small change in the threshold would change the verdict. The rule was fixed before the run and has not been adjusted.
- The verdict is about this model, with its viability definition and parameter set.

## Status

Register 6 is complete. Registers 1–6 now answer, in order: the complete-graph control (R1); the topological metrics (R2, null); the rewiring path (R3); the marginal economy (R4, refuted); the fan-out controls (R5); and the break-point location on the path (R6, SHARP at grid resolution, with the interval reported above). A test of discontinuity, which would need a finer grid inside (0.02, 0.05) and a registered change-point model, is not registered.
