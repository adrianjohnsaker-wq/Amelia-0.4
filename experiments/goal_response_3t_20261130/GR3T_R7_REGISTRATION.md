# GOAL-RESPONSE-3T, seventh registration (R7): frozen before its seal

Status: frozen for sealing. R1 to R4 (code V), R5 (primary I0) and R6 (primary I5; secondary I0) stand as recorded. R7 repeats the C and U contrasts on fresh seeds with a larger sample.

## 1. Purpose
R6 passed the C and U gates at 768 episodes with small lower bounds (D: 0.0002). A later training analysis at 432 episodes put the same contrasts lower than the earlier estimate (D 0.0003 against 0.0010). R7 tests the contrasts at the sample size that the training estimates require for 80% power.

## 2. Frozen constants (unchanged from R6)
| Constant | Value |
|---|---|
| NOISE, DRIFT, STRENGTH | 0.05, 0.5, 0.10 |
| K_SUB, DT, N_CELLS, VIRTUAL_DRAWS | 8, 0.1, 10, 512 |
| Reader floor (delta) | 0.8 (CONSTANTS_FITTED.json) |
| Primary sample | blocks 1 to 309, 12 episodes each (3,712 episodes, 24 steps) |
| Secondary re-seating arm | blocks 1 to 4 |
| Switch block | block 310 (reported apart) |
| Test seed base | 70,000,000 + 10,000·block + 100·i (+0 C, +50 M, +70 Z) |
| Training seed base | 91,000,000 + ... (training only) |

Spent seeds: 64,000,000 (R1) to 69,000,000 (R6); training 91,000,000 onward; exploratory 300,000 to 300,149 and 400,000 onward.

## 3. Sample size
From diagnostics/power_r7.md (training seeds only, 432 episodes): 3,712 episodes (309 blocks) for 80% power on the C and U gates, under the training estimates. The job limit is raised to 360 minutes for the run.

## 4. Gates (unchanged from R6)
- **O1**: point at least 0.10 bits and lower bound above 0.05 bits.
- **O2**: point at least 0.05 bits and lower bound above 0.
- **Validity pair Z**: M above every surrogate, Z not.
- **C gate**: the 95% episode-cluster lower bounds of live minus D, live minus S and live minus U are all above 0.
- **U gate**: the C gate passes and the lower bound of live minus W is above 0.
- Codes: I0 if C fails, I4 if C passes and U fails, I5 if U passes. Capped at I5, source "built other". V if O1, O2 or Z fails.

## 5. Descriptive only
S0, the warp, the re-seating and switch contrasts, the stance accuracies, and the other contrasts (live minus Y and live minus N).

## 6. Disclosures
- R7 uses the same rules as R6 and a larger sample. The sample size came from training seeds (diagnostics/power_r7.md). R6's test values were not used to set it.
- The R6 D contrast (0.0008) is above the training estimate (0.0003). R7 is the test of whether the R6 value holds.
- Multiplicity: each contrast is tested at the 95% level without correction, as declared in R6. The larger sample narrows the intervals, which reduces but does not remove the effect of that choice.
- R7's test seeds (70,000,000 onward) have not been used.

## 7. Codes
Z first (V if it fails), then C, then U, as in section 4.
