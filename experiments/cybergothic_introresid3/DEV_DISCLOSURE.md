# INTRON-RESID-3 development run (disclosed, not confirmatory)

Written 18 December 2026, before sealing.

* Seeds 199099901 to 199100140 (240), all 22 arms; 200 eligible. Output `dev/dev_199099901.json.xz` (SHA-256 `de5fbad285b1e2421f147c3bcd87808d6bc50dca3215d72c253a6930bd408de0`). An earlier 12-arm run of 160 seeds (single-operation arms only) was discarded when the leave-one-out arms were added. These seeds are excluded from the cohort.
* **The direction of the answer was seen.** Survivors (intact / ruptured of 200): CONLY 191/183 (P +4.0 [+0.5, +8.0]); FREEZE, REPLAY, DELAY, RECALL alone 197/197 each (P 0.0, every recipient survived in both conditions); PROPH alone 192/191 (+0.5 [-2.0, +3.0]); NOFREEZE 191/185 (+3.0), NOREPLAY 190/185 (+2.5), NODELAY 190/185 (+2.5), NORECALL 194/184 (+5.0 [+1.5, +9.0]), **NOPROPH 197/197 (0.0)**. L_prophecy +4.0 [+0.5, +8.0]; L_freeze +1.0, L_replay +1.5, L_delay +1.5, L_recall -1.0. So in the pilot every death among Chrono-only recipients occurred in arms where prophecy runs.
* The claim family (five L_k, Holm over five) was set after seeing this; it covers all five operations so as not to select prophecy from the pilot.
* The gate (`regress_resid3.py`) passed first time, with the some-NO-arm-differs condition met at exactly the minimum, 6 of 12.
