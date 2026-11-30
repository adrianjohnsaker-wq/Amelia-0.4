# GOAL-RESPONSE-3T, sixth registration (R6): frozen before its seal

Status: frozen for sealing. R1 to R4 stand as recorded (code V). R5 (primary code I0) stands as recorded. R6 tests the two-way contrasts that R5 did not pass.

## 1. Purpose
R5 passed the order gates (O1, O2) and the validity pair (Z), and failed the two-way contrasts C and U, so its primary code is I0. R6 tests the same contrasts with more episodes, planned from training seeds.

## 2. Frozen constants (unchanged from R5)
| Constant | Value |
|---|---|
| NOISE, DRIFT, STRENGTH | 0.05, 0.5, 0.10 |
| K_SUB, DT, N_CELLS, VIRTUAL_DRAWS | 8, 0.1, 10, 512 |
| Reader floor (delta) | 0.8 (CONSTANTS_FITTED.json) |
| Primary sample | blocks 1 to 64, 12 episodes each (768 episodes, 24 steps) |
| Secondary re-seating arm | blocks 1 to 4 |
| Switch block | block 65 (reported apart) |
| Test seed base | 69,000,000 + 10,000·block + 100·i (+0 C, +50 M, +70 Z) |
| Training seed base | 91,000,000 + ... (training only) |

Spent seeds: 64,000,000 (R1) to 68,000,000 (R5); training 91,000,000 onward; exploratory 300,000 to 300,149 and 400,000 onward.

## 3. Sample size
Chosen from the power analysis on training seeds (diagnostics/power_r6.md): 768 episodes. The training estimates give a pass probability of about 0.94 for the C gate and 0.87 for the U gate. If the true contrasts are half the training estimates, the probabilities are lower; the registration does not assume that.

## 4. Gates
- **O1 and O2**: unchanged from R5. O1: point at least 0.10 and lower bound above 0.05. O2: point at least 0.05 and lower bound above 0.
- **Validity pair Z**: unchanged (M above every surrogate, Z not).
- **C gate (live two-way gain above the delayed, shuffled and uncued controls)**: passes when the 95% episode-cluster lower bounds of live minus D, live minus S and live minus U are all above 0.
- **U gate (live above the content-scrambled partner)**: passes when the C gate passes and the lower bound of live minus W is above 0.
- The codes are the codebook's, as in R5: I0 if C fails, I4 if C passes and U fails, I5 if U passes. Capped at I5, source "built other".

## 5. Descriptive only
S0, the cue-information measure beyond the Z pair, the warp, the re-seating and switch contrasts, and the stance accuracies.

## 6. Disclosures
- R6 repeats R5's contrasts on fresh seeds with more episodes. The rules are unchanged, and R5's result is the reason for the study. R5's test values were not used to set the sample size; the power analysis used training seeds only.
- Multiple contrasts are tested, each at the 95% level, as in the codebook. Each contrast has its own interval and no correction is applied, so the gates are easier to pass than a corrected test would be. This is stated in advance.
- R6's test seeds (69,000,000 onward) have not been used.

## 7. Codes
Z first, then C, then U (as in section 4).
