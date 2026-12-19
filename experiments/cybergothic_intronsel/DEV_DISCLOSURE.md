# INTRON-SEL-1 development run (disclosed, not confirmatory)

Written 19 December 2026, before sealing.

* Seeds 202099901 to 202100050 (150), all five arms; output `dev/dev_202099901.json.xz` (SHA-256 `35bb31b893029f81e12c34e508ab5add35cf6ff4a8cbc418ce535829ba61f4db`). Excluded from the cohort.
* **The direction and size of the answer were seen.** Living hosts at 240 time units, means over 150 seeds: silent 96.8, active 65.0, bare 49.0, second body 104.5 and 62.9. Silent minus active +31.8 [23.2, 40.2] at 240 and +15.3 [9.9, 20.6] at 120; silent minus bare +47.7 [40.2, 55.3]; births silent minus active +15.7 [8.9, 22.4]; no population went extinct. The per-seed standard deviation of the difference is about 53, so 1,200 seeds is large relative to what was seen.
* **Two earlier probes, disclosed.** (1) A first feasibility probe on 12 seeds (202099901 to 912) inserted the segment after the sixth digit of each founder; at that position an active segment can be closed by a later `09` of the founder's own, and offspring (which inherit the second half of a genome) lose part of the segment. It showed silent minus active +28 at 240 (84.3 against 55.8, 12 seeds). The insertion point was moved to the end of the genome. The probe's code was not kept. (2) The same change was rerun on 150 seeds (the first output of that rerun was not saved; the run was repeated with the final harness and saved, with identical numbers).
* The design choices not tuned on the data: the tail length, the bodies (`111`, `750`, chosen so that signatures are unchanged), the horizons, and the seed count. Appending the tail was chosen after the first probe, for the reasons above, not to enlarge the effect; the effect in the first probe was already large.
* At time 0 the silent arm's tail runs in 5 of 252 digits on one test seed (a founder gene header closed by the tail's `09`); the gate requires at least 95% silent.
* The gate (`regress_sel.py`) passed on its first run on the final harness (99.0% silent, 100% run).
* Running time: 150 seeds, five arms, in about 105 seconds on four workers, so the 1,200-seed cohort should take about 15 minutes.
