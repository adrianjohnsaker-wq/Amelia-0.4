# Register 7 result: single-swap ablation of the first accepted rewiring swap

Sealed in `REGISTER_7_SINGLE_SWAP.md` (commit `bf192e8a`, before any run). Data: `register7_11010-11409.jsonl` (3200 rows; 2720 simulation runs and 480 rows recorded as invalid-on-canonical and not run). Analysis: `analyze_register7.py`, output in `analysis_register7_11010-11409.txt`. Seeds 11010–11409, n = 400.

## Registered verdict: UNRESOLVED

The primary estimand is D = Δ1 − ½·Δcum, with viability as viable per event. The mean over analysable seeds is **+0.0046, 95% CI [−0.0008, +0.0101]** (n = 395 analysable). The registered rule gives SUPPORTED only if the CI upper bound is below 0, and REFUTED (spread) only if the lower bound is above 0. Neither holds, so the verdict is UNRESOLVED.

The point estimate leans toward the spread reading: the first swap alone carries about 40% of the prefix's viability drop, against the half that SUPPORTED would require. The interval includes both 0 and small positive values, so this sample does not separate the two readings.

## Main numbers

| Quantity | Mean | 95% CI |
|---|---|---|
| Δcum = v(B02) − v(C1), n = 400 | −0.0418 | [−0.0493, −0.0345] |
| Δ1 = v(S1) − v(C1), n = 400 (descriptive, valid for all seeds) | −0.0167 | [−0.0224, −0.0111] |
| D = Δ1 − ½Δcum, n = 395 | +0.0046 | [−0.0008, +0.0101] |

The ratio of mean Δ1 to mean Δcum is 0.40. This is a descriptive ratio. It was not registered as an estimand and has no interval.

Exclusions for the primary: 5 seeds whose first accepted swap falls after attempt 10 (outside the B02 prefix). None were invalid for S1, which is valid on all 400 seeds.

## Descriptive: single swaps applied alone (valid seeds only)

| k | valid (of 400) | Δv (viable/event), mean [CI] | Δnovel, mean [CI] |
|---|---|---|---|
| 1 | 400 | −0.0167 [−0.0224, −0.0111] | +0.000105 [+0.000001, +0.000210] |
| 2 | 352 | −0.0195 [−0.0264, −0.0126] | +0.000145 [+0.000026, +0.000264] |
| 3 | 321 | −0.0197 [−0.0269, −0.0124] | +0.000148 [+0.000020, +0.000278] |
| 4 | 294 | −0.0157 [−0.0229, −0.0088] | +0.000151 [+0.000020, +0.000280] |
| 5 | 274 | −0.0141 [−0.0216, −0.0067] | +0.000211 [+0.000069, +0.000351] |
| 6 | 279 | −0.0137 [−0.0212, −0.0064] | +0.000121 [−0.000013, +0.000254] |

Validity on the registered seeds was lower than the structural estimate on seeds 8810–9209 for k ≥ 2 (k = 2: 88% against 92%; k = 4: 74% against 78%; k = 5: 68% against 70%). The structural basis was an estimate, and the registered analysis uses the observed valid subset.

## How to read the descriptive results

- **Each single swap alone lowers viability by a similar amount.** The k = 1 effect (−0.017) is the same size as the k = 2–6 effects (−0.014 to −0.020). The first swap is not uniquely responsible for the drop, and no single swap is.
- **The prefix's drop is larger than any single swap alone.** The cumulative drop (−0.042) is about 2.5 times the k = 1 effect. This is consistent with several swaps adding to one another, but the register does not test additivity. Single swaps were applied to the canonical topology, not in sequence, so their effects are not guaranteed to sum.
- **Novelty.** All six novelty contrasts have positive point estimates. For k = 2–5 the interval's lower bound lies just above zero (between +0.00002 and +0.00007). These six contrasts are uncorrected, were not registered as tests, and are not claimed. The per-seed SD of the novelty difference on the rewiring path is about 0.0015 (register 3), so these effects are very small relative to noise.

## What this result does not show

- It does not show that the first swap is the carrier of the effect. The primary is unresolved.
- It does not show that the first swap is not the carrier. The point estimate is compatible with the spread reading, but the interval includes the supported reading.
- It does not test a discontinuity, a threshold in β, or additivity across swaps.
- It does not establish a mechanism for either the viability drop or the novelty change.
- It does not supply a result for k ≥ 2 as an in-sequence effect. Those are single-swap effects on the canonical topology.

## Protocol notes

- Run in eight foreground chunks of 50 seeds (11010–11409) using `run12.py`, with no change to the registered code or cells after sealing.
- Invalid-on-canonical single swaps were recorded and not run, as registered.
- The smoke test on consumed seed 8200 is disclosed in the registration. Nothing from it is used here.
- No registered rule was changed after the data were seen.

## Follow-up that would be needed

A decision on the primary would need a larger sample. The 95% half-width is about 0.005 at n = 395, so resolving an effect near the observed estimate would take roughly four times as many seeds. Any follow-up must be registered and sealed before it is run. The planning SD (0.090) was conservative, and the analysis script does not print the observed SD of D, so a follow-up should measure it in its own analysis.
