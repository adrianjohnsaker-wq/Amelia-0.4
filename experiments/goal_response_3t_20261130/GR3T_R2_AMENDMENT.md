# GOAL-RESPONSE-3T, second registration (R2): amendment and frozen constants

Status: DRAFT. Not sealed. The sealed registration (REGISTRATION_3T.md) stands for its own run, which returned code V (S0 failed). This draft is a new study. It does not revise the sealed result.

## 1. Reason
The sealed run failed S0 because the tissue's own stream had no order. The cause is drift: at DRIFT 0.05 the response repeats the previous zone in 97% of uncued steps (diagnostics/DIAGNOSIS.md). Drift is the lever that restores order.

## 2. Changed constants (all else as REGISTRATION_3T.md)
| Constant | Sealed R1 | R2 |
|---|---|---|
| DRIFT | 0.05 | 0.50 |
| STRENGTH | 0.42 | 0.10 |
| NOISE | 0.05 | 0.05 (unchanged) |
| K_SUB, DT, N_CELLS, VIRTUAL_DRAWS | 8, 0.1, 10, 512 | unchanged |

## 3. How the new values were set (training seeds only, 91,000,000 + e, e < 150)
- STRENGTH: matched the calibration measure (cue-to-next-response information beyond the surrogates) to the GR2 mean 0.0674. At S 0.10 the mean is 0.0664 (attend 0.0664 range per stance: 0.0568 to 0.0758). Values tried: 0.02 (0.0034), 0.05 (0.0176), 0.10 (0.0664), 0.20 (0.1933), 0.30 (0.3403), 0.42 (0.5088).
- Order: uncued twin, 150 episodes, 24 steps: gap 0.216 bits (SE 0.017).

## 4. Pre-registered order check (new check O1, applied before any other test)
- Stream: the uncued twin of each tissue (no cue, indifferent stance), 24 steps, 1 episode per test tissue, with the tissue's own seed.
- Statistic: lag-1 plug-in mutual information of the zone sequence, minus its mean over 20 time-shuffled copies.
- Pass: the point estimate is at least 0.10 bits and its 95% lower bound is above 0.05 bits, over the test episodes.
- Failure: the check fails, the run is V (as S0 under R1). No other test is read.
- The threshold 0.10 bits is set with margin below the training estimate (0.216). The lower bound must clear 0.05 bits.

## 5. Seeds
- Test seeds for R2: base 65,000,000 + the registered offset scheme. The sealed R1 run used 64,000,000+ and consumed them. R2 must not reuse them.
- Training seeds (91,000,000+) were used for the fit above and are not used for any test.
- Exploratory seeds (400000+) are not part of any test.

## 6. Unchanged
- Protocol, stance commitments (SHA-256 before cues), verification V1 to V5, S0 and Z validity, codes, GR2 readers, decoder, the Numogram interface, the switch and re-seating arms, the language layer (still blocked on the key).

## 7. Disclosure
- R2 is a new study. It was motivated by the R1 result and by the order diagnosis. The diagnosis used exploratory seeds and the fits used training seeds only. No test-seed result from R1 is used to set R2 constants.
