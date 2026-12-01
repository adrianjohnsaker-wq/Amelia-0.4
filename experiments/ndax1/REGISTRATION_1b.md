# NDAX-1 Stage 1b — Registration (substrate amendment and confirmatory re-run)

## Why this amendment exists

Stage 1 (`REGISTRATION.md`, `REPORT.md`) ran to completion, but its composition rule (union of parent member sets, feature `frac(Σ f_p)`) collapsed: 96.3% of creations were the same full 12-primitive set, giving only 127 distinct features across 12 452 creations. Its registered verdicts are recorded as they stand. They do not test H1–H3 or H5 and are not evidence for or against the hypotheses.

Stage 1b replaces the substrate and reruns the same registered question, hypotheses, metrics and tests on fresh seeds. The Stage 1 code is preserved as `ndax1_stage1.py` (git history, commit `db1318a` and later).

## Changes from Stage 1 (all others unchanged)

1. **Composition rule (chosen).** Ordered-parent composition. For parents L < R (by entry id), composite feature `feat_d = frac(Σ_k W_L[d][k]·f_L[k] + W_R[d][k]·f_R[k])`. W_L and W_R are 4×4 matrices with entries uniform in [0,1), drawn from the world's dedicated stream `seed·1000+41`, so primitives and targets are unchanged. Member sets are still the union of primitive sets, used only for the ≥2-components criterion.
   - Rationale: each composite depends on its specific ordered parent pair, so features do not converge to a fixed point of set union.
   - Gate: `distinct_feature_frac = distinct rounded features / creations`. Runs with value below 0.5 are a substrate failure. Pilot minimum: 0.978.
2. **Target hit radius `R_HIT = 0.07`** (Stage 1 used 0.25). With the new composition, 0.25 hit all six targets in every pilot run, saturating the utility signal. Rule, stated before selection: choose the largest value in {0.25, 0.15, 0.10, 0.07, 0.05} for which the pilot mean of training-target hits is ≤ 5 of 6. Pilot means (seeds 1–4, active α=2, true core): 0.25 → 6.00; 0.15 → 6.00; 0.10 → 5.75; **0.07 → 3.25 (selected)**; 0.05 → 2.25. The 0.10 value failed the rule by 0.25 and was not used.
3. **Diversity metric and gate** added to output and to `analyze.py` (`diversity_gate`).
4. **Unit test** added: composition does not saturate (distinct fraction > 0.5). The suite has 11 tests, all passing.
5. **Confirmatory seeds 2000–2049** (50 per cell, 20 cells, 1 000 runs). Pilot seeds 1–4 are excluded.

Unchanged from Stage 1: all other frozen parameters (`STEPS`, `TEST_STEPS`, `N_PRIM`, `K_TRAIN`, `K_TEST`, `NOVELTY_MIN` and window, viability thresholds, `PERSIST_MIN`, `REUSE_MIN`, `WS_HAZARD`, α/β/γ/δ/θ, p0, p_rand, `U_RATE`, ablated N); the 20-cell grid; the shuffled-core construction; the D_pos and deficit definitions; the sliding novelty window; the eviction hazard; the transfer protocol; and all primary, secondary and falsification tests.

## Pilot record

`pilot_1b/pilot_seeds1-4_stage1b.jsonl` (80 rows) and `pilot_1b/pilot_analysis.json`. Used for: the composition check, the R_HIT rule above, and the diversity gate. No pilot result was used to choose a comparison, direction, or inferential threshold.

## Frozen code (SHA-256)

Recorded in `SEALED_REGISTRATION_1b_SHA.txt` together with the hash of this file. Files: `ndax1.py`, `test_ndax1.py`, `analyze.py`, `ndax1_stage1.py` (reference only), `FullNumogram.py` (`b6edbe76…`, unchanged).

## Decision rule

- Substrate valid if `diversity_gate.runs_below_0.5 == 0` across the confirmatory batch. If not, the Stage 1b result is reported as a substrate failure and no hypothesis verdict is claimed.
- Hypothesis verdicts follow the pre-registered tests and falsification criteria in `REGISTRATION.md` §Primary outcome and tests and §Falsification, as they apply to the Stage 1b substrate.
- Transfer (H5): the pilot showed trained and fresh unseen hits are low at R = 0.07 (about 1 each). H5 is registered as underpowered at this radius. It will be reported with its test but cannot support a claim either way.

## Sealing

This file is committed before the confirmatory run. Seeds 2000–2049. Output: `results/stage1b/runs.jsonl`.
