# Register 6: break-point test for the transition region in (0, 0.25]

Registered before the run. The commit of this file is the seal. Code: `flow9.py` (unchanged, rewiring path `rewire:<beta>`), `run11.py`, `analyze_register6.py`.

## Question

Register 3 found that most of the novelty change on the rewiring path is already present at β = 0.25, on a five-point grid, and that the linear slope is positive. It did not locate where in (0, 0.25] the change happens, and it did not test whether the change is sharp or gradual. This register asks:

1. Where, on the path, is half of the total novelty rise completed?
2. Is the transition sharp (completed by β = 0.05) or gradual (not completed before β = 0.075)?

The register does not test whether the response is a discontinuity. A grid with spacing 0.02–0.05 can establish that the transition is sharp at that resolution. It cannot establish a discontinuity below that resolution.

## Estimand (fixed)

- Per seed, novel viable per event (nvp) at β ∈ G = {0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25}. The plateau reference is nvp at β = 1 (cell B100, the shuffled topology).
- Pooled over seeds: m_β = mean nvp at β; rise fraction F(β) = (m_β − m_0) / (m_1 − m_0).
- **Half-rise point β50:** the first grid crossing of F ≥ 0.5, linearly interpolated between grid points, with F(0) = 0. Undefined if F never reaches 0.5 on the grid.
- Secondary: β90 (same definition at 0.9), and F(0.02) (the fraction of the rise completed at the first grid point).

## Sharpness rule (fixed)

Bootstrap over seeds: 10 000 resamples, `random.Random(12345)`, two-sided 95% percentile CI for β50.

- **SHARP:** CI upper bound ≤ 0.05.
- **GRADUAL:** CI lower bound ≥ 0.075.
- **UNRESOLVED:** otherwise, or β50 undefined.

The thresholds are set from the resolution of the grid. Under a discontinuity at or below 0.02, β50 lies at or below 0.02 and the upper bound falls below 0.05. A response spread evenly over (0, 0.25] would have β50 near 0.125.

## Important limit on the β axis

The nominal β sets the number of swap attempts (round(β × 500) on the 25 non-loop canonical edges). The realised topology does not move linearly with β. The structural figures below come from the path construction alone, on seeds 8810–9209. They are not outcome data.

| β | accepted swaps (mean) | canonical non-loop edges changed (mean) |
|---|---|---|
| 0 | 0.0 | 0.000 |
| 0.02 | 3.7 | 0.237 |
| 0.05 | 9.0 | 0.418 |
| 0.10 | 18.2 | 0.530 |
| 0.15 | 27.5 | 0.559 |
| 0.20 | 36.6 | 0.572 |
| 0.25 | 45.6 | 0.570 |

Most of the realised change occurs by β ≈ 0.10. Any break point reported here is a break in β on this path, and it must be reported together with the realised change at that point. It must not be presented as a break in the topology's own parameter. A sharp result at β ≈ 0.02 means a sharp response to about a quarter of the realised rewiring.

## Seeds and cells

- Seeds 10210–11009 (n = 800). Outside every consumed range (through 10209).
- Cells B00, B02, B05, B10, B15, B20, B25 (β ∈ G) and B100 (β = 1), desire on, live learning. Eight cells per seed; 6400 runs.

## Sizing

- Paired per-seed SD of the difference from the canonical cell: 0.00146 (register 3, W25 − W00, seeds 8810–9209, structural and outcome data from a consumed range; used only as a noise proxy).
- Total rise from canonical to plateau: about 0.00052 novel viable per event.
- Under a linear ramp over (0, 0.25] the rise slope is about 0.00208 per unit β. The standard error of the half-rise location is then about 0.00005 / 0.00208 ≈ 0.025, giving a 95% half-width of about 0.05 at n = 800. This matches the sharpness thresholds. At n = 400 the half-width would be about 0.07, which is too wide to separate the two verdicts.

## Descriptive (not tested)

- Pooled nvp and viable per event at each grid point and at β = 1.
- Accepted swaps and realised edge change at each grid point (structural, as above).
- F(β) at every grid point.

## Limits

- One nested path per seed. The break location depends on the path's construction, and other paths between the topologies are not tested.
- The grid resolution (0.02–0.05 near the origin) limits what a sharp verdict can show. A discontinuity below 0.02 cannot be separated from a steep ramp.
- The outcome is novelty. Viability is reported descriptively, and the trade-off recorded in registers 1 and 3 applies.
- The verdict is about this model, with its viability definition and its parameter set.

## Predictions

No directional prediction is registered. The verdict follows the rule. Register 3's descriptive means suggest the plateau is reached by β = 0.25 and the realised change saturates by about 0.10, but the register does not use those readings as a forecast.
