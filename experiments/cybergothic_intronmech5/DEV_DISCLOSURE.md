# INTRON-MECH-5 development run (disclosed, not confirmatory)

Written 19 December 2026, before sealing.

* Seeds 212099901 to 212099930 (30) in each topology, all three arms; outputs `dev/dev_hybrid.json.xz` and `dev/dev_canonical.json.xz`. Excluded from the cohort.
* **The direction of the answer was seen, at a size too small to read** (14 hybrid and 24 canonical eligible populations). Hybrid: founder survival natural_D 13, active_D 12, active_PCAP 12 of 14; the cap bound in 4 and n was 0 in 7. Canonical: natural_D 21, active_D 21, active_PCAP 23 of 24; failed-prophecy deaths 3, 2 and 0; the cap bound in 8 and n was 0 in 9. None of these is an estimate.
* Both gates passed on their first run on the final harness (before the pilot): the D arms reproduce INTRON-MECH-3's hashes on 24 eligible seeds in each topology, and the cap bound in 12 of 24 (hybrid) and 5 of 24 (canonical).
* Choices not tuned on the data: the cap definition (RESID-5's), the deadline (48), the seed count (1,800 per topology, for comparable eligible counts to INTRON-MECH-3), the 1.5-point margin.
* Running time: 30 seeds per topology in about three minutes on two workers (with another job running); the cohort should take about three hours.
