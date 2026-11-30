# GOAL-RESPONSE-3T, third registration (R3): frozen before its seal

Status: frozen for sealing. The sealed R1 run (code V, S0 failed) and the sealed R2 run (code V, S0 failed; O1 passed at 0.217 bits) stand as recorded. R3 is a new study on fresh seeds.

## 1. Purpose
The R2 result showed the uncued twin has order (O1) but the GR2 symbols reader does not see order in the cued live stream (S0). R3 registers a reader for the order gate that works on the cued stream, conditional on the cue the partner received.

## 2. Frozen constants
| Constant | Value | Source |
|---|---|---|
| NOISE | 0.05 | unchanged since R1 |
| DRIFT | 0.5 | R2 (training fit and diagnosis) |
| STRENGTH | 0.10 | R2 (training fit: calibration 0.0664 against GR2 0.0674) |
| K_SUB, DT, N_CELLS, VIRTUAL_DRAWS | 8, 0.1, 10, 512 | unchanged |
| Reader floor (delta) | 0.8 | CONSTANTS_FITTED.json (pilot, training seeds) |
| Test seed base | 66,000,000 + 10,000·block + 100·i (+0 C, +50 M, +70 Z) | fresh |
| Training seed base | 91,000,000 + ... | labelled training only |

Spent or excluded seeds: 64,000,000 (R1), 65,000,000 (R2), 91,000,000 (training), 300,000 to 300,149 and 400,000 onward (exploratory fits and diagnosis).

## 3. Design
Unchanged from R2 except where stated: 4 primary blocks of 12 episodes (48 episodes, 24 steps), the secondary re-seating arm, the switch block (reported apart), the absorbing Warp interface, the stance commitments, the controls (L, C, U, Y, D, S, W, N, M, Z), the GR2 readers and decoder, and the codebook's codes.

## 4. Order gates (both must pass)
- **O1 (uncued twin)**: per episode, the lag-1 plug-in mutual information of the uncued twin's zone sequence minus its mean over 20 time-shuffled copies. Mean over episodes; 95% episode-cluster interval (20,000 resamples).
- **O2 (cued stream, conditional on the cue)**: per episode, I(r_t ; r_{t-1} | c_t) with c_t the interface's origin at t (the cue the partner received) and r_t the partner's live response, minus its mean over 20 shuffles of r within the episode (cues kept). Mean over episodes; 95% episode-cluster interval.
- **Pass rule, for each of O1 and O2**: point estimate at least 0.10 bits, and the lower bound of the 95% interval above 0.05 bits.
- **Failure**: the run is code V with the failed gate named. No further test is read.

## 5. Descriptive only
- S0 (structure-only symbols reader, live minus shuffled): reported in full, but no longer a gate. It failed in R2 with mean difference +0.0006 [−0.037, +0.038].
- Every other contrast and code rule as in R2.

## 6. Evidence for the rule (training seeds only; no test seed used)
| Check | Stream | Point (bits) | 95% interval | Result |
|---|---|---|---|---|
| O1 | R3 settings, training blocks 6 to 9 (48 episodes) | 0.176 | [0.116, 0.240] | pass |
| O2 | R3 settings, training blocks 6 to 9 (48 episodes) | 0.110 | [0.063, 0.161] | pass |
| O1 | R1 settings (DRIFT 0.05, STRENGTH 0.42), training blocks 6 to 9 | 0.009 | [−0.001, 0.020] | fail |
| O2 | R1 settings, training blocks 6 to 9 | 0.006 | [−0.015, 0.027] | fail |

The negative control shows both gates separate an ordered stream from an unordered one. The O2 training point estimate is 0.010 above its threshold, so R3's outcome is uncertain by design, and the threshold was not moved to make it pass.

## 7. Disclosures
- The S0 gate was demoted to descriptive after the R2 result. The change is made after seeing R2's outcome, and it is disclosed here. The order gate that replaces it (O2) was chosen after R2, using training seeds only.
- O2 was developed after R2's outcome, which motivated it. Its threshold (0.10, lower bound 0.05) is the same rule as O1's, set in the R2 amendment before any R3 data.
- Exploratory diagnosis (seeds 400,000 onward) informed R2's drift choice. No R3 choice used any test seed.
- R3 uses a new test seed base (66,000,000). Its results do not bear on R1 or R2.

## 8. Codes
Unchanged from R2 apart from the gates: V if O1 fails, V if O2 fails, then the validity pair Z, then C and U as before. Capped at I5, source "built other".
