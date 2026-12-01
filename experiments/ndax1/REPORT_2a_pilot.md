# NDAX-1 Stage 2a — Pilot report (seeds 4000–4019): ANCHOR FAILED, NO DECISION

Registration: `REGISTRATION_2a.md` (sealed, `SEALED_REGISTRATION_2a_SHA.txt`). Pilot: `stage2a/pilot_4000-4019.jsonl` (80 runs, 4 cells × 20 seeds).

## Status

**The pilot is invalid under its own registration.** The anchor check required both uncapped cells to fall inside the Stage 1c moderate true-core bootstrap CI, [0.0921, 0.1062]. Both fell outside: uncapped true 0.108, uncapped shuffled 0.107. The registration says to stop and not read the depth-2 effect. This report records that and does not apply the decision rule.

## Diagnosis: the code has not drifted

- An exact-reproduction check passes. The uncapped code, run on seeds 3000–3004 (both cores), reproduces the sealed Stage 1c rows on all 360 compared fields with zero mismatches.
- The statistical anchor was mis-specified. It compared a **20-seed** pilot estimate against a **50-seed** interval. Per-seed yield SD in the uncapped pilot is 0.019, so the 20-seed pooled yield carries standard error about 0.004. The observed 0.108 sits about 2 SE above the 1c mean of 0.0994, which a 20-seed sample can produce from seed sampling alone.
- The 1c interval is therefore the wrong yardstick for a 20-seed pilot. Changing the test now would be a post-hoc change to the registration, so I have not made it.

## Exploratory numbers (not decision-grade)

| Quantity | Value |
|---|---|
| Depth-2 yield, true | 0.0278 |
| Depth-2 yield, shuffled | 0.0268 |
| Depth-2 pooled ratio, true / shuffled | 1.035 |
| Effect E = ratio − 1 | +3.5% (seed-bootstrap 95% CI 0.7% to 6.2%) |
| Refused attempts (depth-2, true / shuffled) | 204 499 / 228 192 of accepted connections |
| Per-seed log-ratio SD at depth 2 | 0.061 (vs 0.037 at 1c) |

Had the anchor passed, |E| = 3.5% would fall in the **yield-locked** band (below 5%). It is reported only as exploratory. The CI's upper bound reaches 6.2%, and the per-seed SD is about 1.6× larger than at 1c, so the pilot cannot cleanly separate the below-5% band from the 5–10% inconclusive band.

Depth-2 cuts yield by about 73% (from ~0.108 to ~0.028), with the same core-dependence structure as 1c (no clear core effect).

## Options for the next decision (needs your call)

1. **Re-register the anchor as an exact-reproduction check.** This is the test that actually detects code drift, and it passes here. Then the pilot is valid, and the decision rule is applied to E = +3.5% (yield-locked band). It is a rule change made after seeing the anchor result, so it has to be stated as an amendment and declared as such.
2. **Keep the statistical anchor and rerun the pilot on fresh seeds (4020–4059, 40 seeds).** The interval is still the 50-seed 1c CI, so a 40-seed pilot is closer to a fair test but still mis-specified. A fresh run is also not a fully clean fix.
3. **Stop at the scoping result.** Report depth-2 as untested, not null, and keep the 1c scoping claim as it stands.

My recommendation is option 1, declared as an amendment, with the exact-reproduction check as the anchor. The statistical anchor should be reported as a diagnostic only.
