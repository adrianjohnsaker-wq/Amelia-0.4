# INTRON-RESID-1 development run (disclosed, not confirmatory)

Written 18 December 2026, before any sealing.

* Seeds 195099901 to 195100020 (120), all 14 arms; 103 eligible. Output `dev/dev_195099901.json.xz` (SHA-256 `9f85fcb66153b65bf079c87b128c8ac1e57272988399bd9adda9e8728f0f2a75`). An earlier eight-arm run of the same seeds was discarded when DZ, DC and DA were added. These seeds are excluded from the confirmatory cohort. Runtime about 65 s.
* **The direction of the answer was seen.** P_N +6.8 [1.0, 12.6]; P_D +4.9 [0.0, 9.7]; P_ALL 0.0 [0.0, 0.0] (102 of 103 recipients survive in both stop conditions: a ceiling); P_DZ +1.9 [-1.9, 5.8]; P_DF +2.9; P_DA +4.9; **P_DC -1.0 [-2.9, 0.0]**, so P_D minus P_DC is +5.8 [1.9, 10.7] and P_D minus P_DZ +2.9 [-1.9, 7.8].
* The third registered claim was chosen from this (Chrono rather than Zino). On the pilot the three claims give R1 p = 0.063, R2 p = 0.063, R3 p = 0.005; by Holm only R3 passes. The confirmatory cohort is about seven times larger.
* Ruptured recipients execute two to three times as many non-dangerous operations as intact ones (for example corrupt 94 versus 32, timesplice 192 versus 115). Meltdown deaths occurred only in the N arms (6 of 11 deaths).
* The gate (`regress_resid.py`) passed after one fix: the first draft logged suppressed dangerous operations under a different event name than INTRON-MECH-1, which changed the digests.
