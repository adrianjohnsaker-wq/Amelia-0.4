# INTRON-RESID-6 development run (disclosed, not confirmatory)

Written 19 December 2026, before sealing.

* Seeds 208099901 to 208099940 (40; 36 eligible), canonical topology, all eight arms; output `dev/dev_208099901.json.xz`. Excluded from the cohort.
* **The direction and size of the answer were seen** (36 populations, so wide intervals). Survival of intact against ruptured: N 33 against 25 of 36 (P_N +22.2 points [+2.8, +41.7]); D 33 against 31 (+5.6 [−5.6, +16.7]); DC 36 against 36 (0); PROPH 34 against 32 (+5.6 [0.0, +13.9]). The direction matches the hybrid chain; the residual cannot be judged at this size.
* **Engine compatibility.** The R7 engine in hybrid mode with `stop_trial.py` from the older engine reproduces INTRON-RESID-1's sealed event-log hashes exactly (checked on its first twelve eligible seeds in the gate, and on three seeds in a probe before the gate was written). No change was made to any engine file. The harness asserts that `stop_trial` is the older engine's file and that `digit_world` is the R7 engine's.
* Choices not tuned on the data: the four sets (the same operation families as INTRON-MECH-3 and INTRON-RESID-1 to 4), the deadline (24, as RESID-1), the seed count (chosen so that about 2,700 eligible populations give a standard error of about 1 point on each P_k). The gate passed on its first run on the final harness in both topologies.
* Running time: 40 seeds, eight arms, canonical, in about 90 seconds on four workers; 3,000 seeds should take about 80 minutes.
