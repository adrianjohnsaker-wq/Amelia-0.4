# INTRON-RESID-5 development run (disclosed, not confirmatory)

Written 19 December 2026, before sealing.

* Seeds 201099901 to 201100020 (120), all arms; 105 eligible, ALT arm run in 80. Output `dev/dev_201099901.json.xz` (SHA-256 `b8f63622ad7bdc1e8d48defe58b4d886fa2733e9f8d40ff31850adac6261b56b`). Excluded from the cohort.
* **The direction of the answer was seen.** Survivors of 105: intact CONLY 103, ruptured CONLY 99, intact NOKILL 105, ruptured NOKILL 104, ruptured PCAP 103. Recipient forecasts placed / failed / failed-prophecy deaths: intact 14 / 2 / 2, ruptured 26 / 5 / 5, ruptured capped 9 / 1 / 1, ruptured with nonlethal failure 27 / 6 / 0. On the 80 populations in which the ALT arm ran, ruptured 09 to 90 74 and ruptured 09 to 00 74 survived (intact 79). The cap bound in 39 of 105 populations; in 72 the intact recipient executed no prophecy operation. At this size K1 (+2.9 [-1.9, 7.6]) is not separable from zero; K2 (+3.8 [0.95, 7.6]) is nominally clear; the equivalence intervals are far wider than the registered margin. Nothing was tuned on these data: the arms, the margin and the seed count were chosen before the run.
* The gate (`regress_resid5.py`) passed on its first full run, when its stop-digit check was still a placeholder. The check was then completed (the arms now record the two digits at the stop codon) and the pilot run; the gate was re-run afterwards with the completed check and passed.
* Runtime: 120 seeds in about 60 s on four workers, so the 3,600-seed cohort should take about 30 minutes.
