# Register 7: single-swap ablation of the first accepted rewiring swap

Registered before the run. The commit of this file is the seal. Code: `flow11.py` (flow9 body plus `path_swaps` and `single_swap_edges`; proc `single:<k>`), `run12.py`, `analyze_register7.py`. The commit that adds these files is the only seal; no run output exists for this register at the time of sealing.

## Question

Register 6 located the half-rise of novelty and viability along the rewiring path at β ≈ 0.03, but β is a nominal attempt budget. At β = 0.02 the realised rewiring is a prefix of about 3.7 accepted double-edge swaps. This register asks one question about that prefix:

1. Does the first accepted swap, applied alone to the canonical topology, account for at least half of the viability drop that the β = 0.02 prefix produces?

The register does not test whether the response is a discontinuity. It identifies which swap carries the viability effect. It does not establish a mechanism, and it does not establish that any single swap is the cause of any break in β.

## Estimands (fixed)

Per seed s, with v(s, c) = viable / events for cell c (the v5 viability criterion: every adjacent pair has W_d ≥ θ):

- Δcum(s) = v(s, B02) − v(s, C1): the viability change produced by the β = 0.02 prefix.
- Δ1(s) = v(s, S1) − v(s, C1): the viability change produced by the first accepted swap alone.
- **Primary, D(s) = Δ1(s) − ½·Δcum(s).** The mean of D over analysable seeds is the primary estimand. D ≤ 0 means that the first swap's drop is at least half of the prefix's drop. Δcum is negative on average (register 6: −0.046), so the first swap has to be at least half as negative as the prefix.
- Secondary (descriptive only): for k = 1..6, Δk(s) = v(s, Sk) − v(s, C1) and the novelty change nk(s) = n(s, Sk) − n(s, C1), where n = novel viable / events. Also the ratio of mean Δk to mean Δcum.

## Decision rule (fixed)

- **Analysable:** at least 380 of the 400 registered seeds satisfy the inclusion rule below. Otherwise the primary is reported as not analysable and no verdict is given.
- Bootstrap over seeds: 10 000 resamples, `random.Random(12345)`, two-sided 95% percentile CI for mean D.
- **SUPPORTED:** CI upper bound < 0. The first swap alone carries at least half of the β = 0.02 viability drop.
- **REFUTED (spread):** CI lower bound > 0. The first swap carries less than half of the drop.
- **UNRESOLVED:** otherwise.

## Inclusion and exclusion (fixed)

- The first accepted swap of the rewiring stream (`flow11.path_swaps`, same stream as `rewire:<β>`) must fall within the β = 0.02 prefix, which is round(0.02 × 20 × 25) = 10 attempts. Seeds whose first accepted swap falls later are excluded from the primary. On seeds 11010–11409 this structural count is 5 (checked before the seal, no outcome data), leaving 395 analysable seeds, above the 380 floor.
- A single swap k is applied to the canonical topology, using its slot pair from the stream. It is **invalid on canonical** if the new edges are loops, duplicate an existing canonical edge, or share a target with the other swapped slot. Invalid single swaps are recorded as rows with `invalid: true` and are not run. They are excluded from the secondary contrasts for that k only.
- No other seed or row is excluded. Simulation runs that fail to complete are reported and not replaced.

## Cells and seeds

- Seeds **11010–11409** (n = 400), outside every consumed range (through 11009). The structural checks in this document used seeds 8810–9209, which contain no outcome data used here.
- Cells: **C1** (`orange`, canonical), **B02** (`rewire:0.02`), **S1–S6** (`single:1` … `single:6`). Desire on, live learning. Up to eight cells per seed.

## Structural basis (not outcome data)

Computed on seeds 8810–9209 from the path construction alone:

| k | valid on canonical (of 400) | rate |
|---|---|---|
| 1 | 400 | 100% |
| 2 | 369 | 92.3% |
| 3 | 349 | 87.3% |
| 4 | 310 | 77.5% |
| 5 | 281 | 70.3% |
| 6 | 281 | 70.3% |

- The first accepted swap is inside the β = 0.02 prefix on 398 of 400 seeds.
- Degree preservation holds for every valid single swap.

An earlier estimate on 100 seeds (8810–8909) gave validity 100, 94, 88, 84, 67 and 73. The 400-seed figures above supersede it.

## Sizing

- Planning SD of D = 0.090. This is a conservative planning value. The observed per-seed SD of Δcum in register 6 (B02 − B00, seeds 10210–11009) was 0.072, and the per-swap SD has not been measured before this register.
- Expected analysable n = 398, so SE = 0.090 / √398 ≈ 0.0045.
- Power to obtain CI upper < 0 with the true mean D = −0.015 (one third of the register 6 drop of −0.046): **0.91**.
- If the first swap alone carries the whole drop, D = −0.023 and power is about 1.
- If the drop is spread evenly over the ≈ 3.7 accepted swaps of the prefix, D ≈ +0.011 and the register would return REFUTED (spread) with high probability.

## Descriptive, not tested

- Δk and nk, with bootstrap CIs, for k = 1..6, computed on valid seeds for each k. Exclusion counts for each k.
- Novelty is not inferential. The per-seed SD of the novelty difference on the rewiring path is about 0.0015 (register 3), and a single swap is expected to change novelty far less than that. Novelty single-swap effects are reported only as descriptive values.

## What each verdict means

- **SUPPORTED:** on this path, at β = 0.02, the first accepted swap alone accounts for at least half of the viability drop. The swap is a carrier of the effect in this sample. The result does not show a discontinuity and does not show a threshold in the topology's own parameter.
- **REFUTED (spread):** the viability drop is distributed across the prefix's swaps. No single swap carries the effect.
- **UNRESOLVED:** the data do not separate these readings at this sample size.
- In all three cases the register reports exclusion counts and the realised swap counts alongside the verdict.

## Disclosures

- **Smoke test on a consumed seed.** The single-swap condition was executed once on seed 8200 (inside a consumed range) to check the code path. The printed counts (events, novel viable, viable) were not analysed and are not used in any estimate or decision rule above.
- The 100-seed structural check was superseded by the 400-seed figures.
- No outcome from seeds 8810–9209 enters this register.

## Limits

- The single swap is applied to the canonical topology. For k ≥ 2 it is not in the context of the earlier swaps of the stream, so k ≥ 2 results describe each swap alone and are not the in-stream k-th swap.
- Validity is not uniform across k, and invalid single swaps are excluded, so the k ≥ 2 contrasts describe the valid subset.
- The register tests the first swap's share of the viability drop at one nominal β (0.02). It does not test other β values, and it does not test a discontinuity.
- Simulations are stochastic (routing is sampled, with live learning). Outcome differences are paired by seed but still carry run-to-run noise.
