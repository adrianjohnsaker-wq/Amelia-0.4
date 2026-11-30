# GOAL-RESPONSE-3T, fourth registration (R4): frozen before its seal

Status: frozen for sealing. R1 (code V, S0 failed), R2 (code V, S0 failed; O1 passed) and R3 (code V, O2 failed; O1 passed at 0.295 bits) stand as recorded. R4 is a new study on fresh seeds.

## 1. Purpose
R3's O2 reader (order on the cued stream, conditional on the cue) did not pass on fresh seeds, at 48 episodes. R4 keeps the same reader and gate rules and sets a larger sample size from a power analysis on training seeds.

## 2. Frozen constants
| Constant | Value |
|---|---|
| NOISE | 0.05 |
| DRIFT | 0.5 |
| STRENGTH | 0.10 |
| K_SUB, DT, N_CELLS, VIRTUAL_DRAWS | 8, 0.1, 10, 512 |
| Reader floor (delta) | 0.8 (CONSTANTS_FITTED.json) |
| Test seed base | 67,000,000 + 10,000·block + 100·i (+0 C, +50 M, +70 Z) |
| Training seed base | 91,000,000 + ... (training only) |

Spent or excluded seeds: 64,000,000 (R1), 65,000,000 (R2), 66,000,000 (R3), 91,000,000 (training), 300,000 to 300,149 and 400,000 onward (exploratory).

## 3. Sample size (changed from R3)
- Primary: blocks 1 to 32, 12 episodes each, 384 episodes, 24 steps. R3 had 48 episodes (blocks 1 to 4).
- Secondary re-seating arm: blocks 1 to 4 (unchanged in kind).
- Switch block: block 33 (reported apart).
- Power analysis (diagnostics/power_r4.py): training blocks 6 to 21, 192 episodes. The O2 per-episode gap has mean 0.095 bits and standard deviation 0.196. Simulated pass probability for the unchanged rule (point at least 0.10 and lower bound above 0.05), by true effect:

| Episodes | True 0.095 | True 0.110 | True 0.130 |
|---|---|---|---|
| 96 | 0.40 | 0.70 | 0.93 |
| 192 | 0.37 | 0.76 | 0.98 |
| 288 | 0.33 | 0.80 | 1.00 |
| 384 | 0.30 | 0.84 | 1.00 |
| 576 | 0.27 | 0.89 | 1.00 |

- Reading of the table: when the true effect is near the threshold, more episodes do not raise the pass probability much. The chosen 384 gives 0.84 power at 0.110 and 1.00 at 0.130. At 0.095 the rule passes about 30% of the time at any sample size, so a pass or fail would be uninformative there. A fail at R4 does not by itself show there is no order.

## 4. Order gates (both must pass; unchanged from R3)
- **O1 (uncued twin)**: per episode, lag-1 plug-in mutual information of the uncued twin's zones minus its mean over 20 time-shuffled copies. Mean over episodes; 95% episode-cluster interval (20,000 resamples).
- **O2 (cued stream, conditional on the cue)**: per episode, I(r_t ; r_{t-1} | c_t) with c_t the interface's origin at t and r_t the partner's live response, minus its mean over 20 shuffles of r within the episode. Mean over episodes; 95% episode-cluster interval.
- **Pass rule, each of O1 and O2**: point at least 0.10 bits, and the lower bound above 0.05 bits.
- **Failure**: code V with the failed gate named. No further test is read.

## 5. Descriptive only
S0 (structure-only symbols reader, live minus shuffled), the cue-information measure (M and Z), the warp, the re-seating and switch contrasts, and the two-way gains. Every descriptive result is reported in full, and none of them can change a code.

## 6. Evidence for the gates (training seeds only)
- Training blocks 6 to 9 (48 episodes): O1 0.176 [0.116, 0.240]; O2 0.110 [0.063, 0.161].
- Training blocks 6 to 21 (192 episodes): O2 mean 0.095 per episode; the 48-episode slices gave 0.110, 0.103, 0.055 and 0.112.
- Negative control on the R1 settings (DRIFT 0.05, STRENGTH 0.42), training blocks 6 to 9: O1 0.009 [−0.001, 0.020]; O2 0.006 [−0.015, 0.027]. Both fail, so the gates separate ordered from unordered streams.
- R3's test result: O2 0.047 [−0.015, 0.113] at 48 episodes, consistent with an effect near the training estimate and below the threshold.

## 7. Disclosures
- The sample size was changed after R3's outcome. The reason is the power analysis above, which used training seeds only. The change is disclosed here.
- The threshold (0.10 bits, lower bound 0.05) is unchanged from R2 and R3. It sits close to the estimated effect, and the registration says so. It was not moved to make R4 pass.
- The gate O2 was developed after R2 and is unchanged since R3.
- R4's test seeds (67,000,000 onward) have not been used for any run or analysis.

## 8. Codes
V if O1 fails, V if O2 fails, then the validity pair Z, then C and U as before. Capped at I5, source "built other".
