# INTRON-RESID-2 development run (disclosed, not confirmatory)

Written 18 December 2026, before any sealing.

* Seeds 198099901 to 198100020 (120), all ten arms; 104 eligible. Output `dev/dev_198099901.json.xz` (SHA-256 `b3022697eda707403a2f7a9a275986b9ab60ee1ad6aff0444e163bccf14e5865`). These seeds are excluded from the confirmatory cohort. Runtime about 1 min 45 s on two workers (the WIRE-1 cohort was using the other cores).
* **The direction of the answer was seen.** P_CONLY +6.7 [+2.9, +11.5]; P_D +1.0 [0.0, +2.9]; P_ZONLY, P_AONLY and P_ALL 0.0 (every recipient survived in both stop conditions in those arms). Survivors, intact/ruptured: D 102/101, CONLY 103/96, ZONLY 104/104, AONLY 104/104, ALL 104/104 of 104. Operations executed: CONLY 154 intact, 372 ruptured; ZONLY 185, 442; AONLY 88, 198.
* The claim family was written after INTRON-RESID-1's results and this pilot. S1 to S3 follow from the pilot's pattern.
* Post-hoc, from the INTRON-RESID-1 results (not registered there): the Zino-suppression arm suppressed nearly the same volume of operations as the Chrono-suppression arm (2,053 against 2,000 in intact recipients, 4,472 against 4,358 in ruptured) yet left the residual in place; P_DZ minus P_DC +2.17 [+0.81, +3.52] (label `intron-resid-1-posthoc-v1`, 20,000 resamples). That is exploratory and the volume match is by total count only.
* The gate (`regress_resid2.py`) passed first time.
