# INTRON-MECH-1 development run (disclosed, not confirmatory)

Written 17 December 2026, before the registration was sealed.

* Seeds 188099901 to 188099940 (40), all six arms. 35 had an eligible encounter. Output `dev/dev_188099901.json.xz` (SHA-256 `f0e215a944736d44b125efb9a218205ae1090ed8f4e1628bb17293d1d324d8e0`), analysis `dev/dev_analysis.json`. These seeds are excluded from the confirmatory cohort.
* Arm totals among the 35 (survived / meltdown deaths / dangerous opcodes executed or suppressed):

| arm | survived | meltdown | executed | suppressed |
|---|---|---|---|---|
| intact, execute | 33 | 1 | 29 | 0 |
| intact, suppress | 34 | 0 | 0 | 34 |
| ruptured, execute | 24 | 8 | 100 | 0 |
| ruptured, suppress | 32 | 0 | 0 | 105 |
| active, execute | 24 | 8 | 101 | 0 |
| active, suppress | 31 | 0 | 0 | 110 |

* **The direction of the answer was seen.** Suppression removed most of the ruptured-minus-intact and active-minus-intact survival gap in these 35 recipients (protection with the opcodes executed +25.7 points for both, with them suppressed +5.7 and +8.6). Intervals at n = 35 are wide. This registration is not blind to that.
* The gate (`regress_mech.py`) passed: with suppression off the harness reproduces the frozen R6 trial's event-log hashes and the public BIRTH-1 survival and birth counts for the first 40 BIRTH-1 seeds (31 eligible).
* Wall time: 40 seeds in 16 s on four workers.
