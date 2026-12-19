# INTRON-MECH-4 development run (disclosed, not confirmatory)

Written 19 December 2026, before sealing.

* Seeds 210099901 to 210099930 (30) in each topology, all four arms; outputs `dev/dev_hybrid.json.xz` and `dev/dev_canonical.json.xz`. Excluded from the cohort.
* **The direction of the answer was seen, at a size too small to read** (21 hybrid and 24 canonical eligible populations). Hybrid: founder survival natural_D 19, active_D 18, natural_DNK 19, active_DNK 19 of 21; P_D +4.8 points [0.0, +14.3]; non-lethal failures recorded in 1 of 84 branches. Canonical: natural_D 20, active_D 23, natural_DNK 24, active_DNK 24 of 24; P_D −12.5 [−25.0, 0.0]; four natural_D founders died of failed forecasts and all four survived under DNK. These are 21 and 24 populations; none of them is an estimate. They do show that a failed forecast of the founder is rare (1 to 4 events in 30 seeds), so the cohort's contrast N2 will rest on few events and may be small whichever way it falls.
* Both gates (before the pilot) passed on their first run on the final harness: in the hybrid topology 13 populations checked and 1 non-lethal failure recorded (the first 12 had none, so the gate used a thirteenth, as written); in the canonical topology 12 checked and 3 recorded. In both, the D arms reproduce INTRON-MECH-3's hashes.
* Choices not tuned on the data: the sets (D and DNK, from INTRON-MECH-3 and INTRON-RESID-5), the deadline (48), the seed counts (those of INTRON-MECH-3, for comparable eligible counts).
* Running time: 30 seeds in each topology in about two minutes in total on four workers. The cohort should take about an hour.
