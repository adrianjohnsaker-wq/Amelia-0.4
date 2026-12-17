# MUT-1 results

Sealed at `e30e1b95` (registration and SHA-256 of every frozen file); cohort run afterwards on the registered 128 seeds (187000001 to 187000128), 108 cells, 13,824 worlds, no deviation.
Raw results `results/mut1_cohort.json.xz` (SHA-256 `23b344234747d9e2305708c549365789042422ef9da1be739f8b86236d789655`), analysis `results/analysis.json`.
**Gate:** `GATE PASS` before and after the cohort (base = 1, K = 0 reproduces the archived engine on seeds 1 to 3). **Replay audit:** 48 worlds re-run, 0 mismatches.
**Guards:** no cell is censored by the cap diagnostic (largest near-cap fraction 0.094), none by trigram saturation (largest mean vocabulary fraction 0.56), and all six volume matches are accepted (constant over surplus-driven volume 0.92 to 1.01).
All 12 registered claims were evaluable. All results are about the **extended** model (surplus-driven mutation rule added to the archived engine).

## Registered claims (Holm step-down at 0.05 over 12; 20,000 seed-cluster resamples)

P_c = canonical Numogram, S = 1.2. P_o = random graph with one Warp exit, S = 1.0.

| Claim | Contrast | Estimate [95%] | p (Holm threshold) | Result |
|---|---|---|---|---|
| A_Pc | novelty per birth (25,50], K = 1 minus K = 0 | +4.49 [3.90, 5.09] | 0.0001 (0.0042) | supported |
| A_Po | same | +2.97 [2.57, 3.36] | 0.0001 (0.0063) | supported |
| B_Pc | meltdowns per birth, K = 1 minus K = 0 | +0.168 [0.127, 0.217] | 0.0001 (0.0045) | supported |
| B_Po | same | +0.045 [0.033, 0.059] | 0.0001 (0.0071) | supported |
| E_Pc | births per world, K = 1 minus K = 0 | +136.8 [115.2, 158.9] | 0.0001 (0.0050) | supported |
| E_Po | same | +46.6 [36.6, 56.9] | 0.0001 (0.0083) | supported |
| C_Pc | novelty, surplus-driven minus volume-matched constant | +0.27 [−0.19, +0.74] | 0.2438 (0.0500) | inconclusive |
| C_Po | same | +0.62 [+0.33, +0.91] | 0.0001 (0.0100) | supported |
| D_Pc | meltdowns per birth, surplus-driven minus matched | −0.047 [−0.097, −0.001] | 0.0455 (0.0167) | inconclusive |
| D_Po | same | +0.007 [−0.004, +0.018] | 0.2011 (0.0250) | inconclusive |
| F_Pc | births per world, surplus-driven minus matched | +58.5 [44.8, 72.1] | 0.0001 (0.0056) | supported |
| F_Po | same | +19.5 [12.1, 26.8] | 0.0001 (0.0125) | supported |

C, D and F average the contrast over K in {0.3, 1, 3}. Inconclusive is not equivalence.

## Reading

* **Dose (A, B, E): supported at both points.** With no mutation at all the worlds are sterile and almost free of heat deaths (one meltdown in 2,176 worlds); surplus-driven mutation raises novelty, births and meltdown deaths per birth together. In the extended model, capacity, heat deaths and new opcode trigrams are mutation-born.
* **Allocation (C, D, F): partly.** At equal mutation volume, applying mutation to hosts in proportion to their surplus gave more births at both points (F) and more novelty at the open point (C_Po); the novelty difference at the canonical point is inconclusive. It did **not** reduce or raise meltdowns per birth measurably (D inconclusive; D_Pc is nominally below zero at p = 0.0455, which does not meet the Holm threshold of 0.0167).
  So the heat cost tracks the volume of mutation, and the capacity benefit depends on where the mutation falls.

## Descriptive (not registered), K curve, base = 0 (survival, post-founding births per world, meltdowns per birth, novelty per birth in (25, 50])

| Cell | K = 0 | K = 0.3 | K = 1 | K = 3 | Native |
|---|---|---|---|---|---|
| Canonical S = 1.0 | 0.00, 27, 0.000, 2.6 | 0.09, 31, 0.084, 2.2 | 0.23, 46, 0.201, 5.4 | 0.25, 74, 0.324, 9.1 | 0.14, 68 |
| Canonical S = 1.2 | 0.12, 44, 0.000, 2.1 | 0.43, 101, 0.115, 4.3 | 0.63, 181, 0.168, 6.6 | 0.70, 220, 0.274, 8.1 | 0.53, 154 |
| Canonical S = 1.6 | 0.61, 79, 0.000, 2.5 | 0.87, 393, 0.149, 4.9 | 0.92, 520, 0.171, 5.8 | 1.00, 572, 0.175, 6.6 | 0.91, 420 |
| Canonical S = 2.0 | 0.93, 149, 0.000, 2.7 | 0.96, 809, 0.116, 4.4 | 0.98, 910, 0.112, 5.3 | 1.00, 904, 0.111, 5.9 | 1.00, 791 |
| One Warp exit S = 1.0 | 0.47, 73, 0.000, 4.6 | 0.60, 93, 0.010, 5.9 | 0.70, 120, 0.045, 7.5 | 0.86, 156, 0.087, 9.4 | 0.94, 167 |

Survival also rises with K, and at the low S, surplus-driven mutation at K = 3 persists at least as often as the native engine (canonical S = 1.0: 0.25 against 0.14; S = 1.2: 0.70 against 0.53), although its volume there is below the native rate. Survival was not a registered measure.
At high S, births saturate near K = 0.3 to 1 and meltdowns per birth stop rising (canonical S = 2.0: 0.116, 0.112, 0.111).
The full 108-cell table, the structural matrix measure and persisting genome strings (descriptive only, noisy) are in `results/analysis.json`.

## Limits that bear on these results

The rule is an addition to the model. The dose claims compare a sterile world with one still less mutable than the native engine. Novelty counts new executed opcode trigrams and saturates well below the guard here (0.56 at most) but is not adaptive novelty.
The sterile baseline reaches the window less often (reach 0.31 canonical, 0.83 open at the claimed points), so A is estimated on its most productive worlds and is conservative. Births per world include extinct worlds. Same code and same analyst: replay is reproducibility, not independence.
