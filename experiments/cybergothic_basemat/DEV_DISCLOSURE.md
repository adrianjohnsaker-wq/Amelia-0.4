# BASE-1 development run (disclosed, not confirmatory)

Written 23 December 2026, before any seal. Seeds 215099901 to 215099940 (40) in each topology, three arms (`dev/pilot.py`; output in `dev/pilot_hybrid.txt`, `dev/pilot_canonical.txt`). **The direction and rough size of the answer were seen.**
* Hybrid, living hosts at 240: natural 52.1, cut 38.4 (−13.7 [−27.0, −0.05]), inert 49.6 (−2.5 [−15.7, +10.8]); entropy 2.06, 1.53 (−0.53 [−0.84, −0.24]), 2.11 (+0.05); extinct 0, 6, 0 of 40.
* Canonical: living 29.7, 24.1 (−5.6 [−15.5, +4.3]), 36.8 (+7.1 [−2.3, +16.9]); entropy 2.01, 1.34 (−0.67 [−0.97, −0.37]), 1.95; extinct 0, 9, 0 of 40.
* Implementation: first version; the gate (eight seeds per topology) passed on its first run in both topologies. Choices not tuned on the data: the arm definitions (cut = engine's own recycling switch; inert = skipping the necrotic mutation), the outcomes, the horizon, the seed count.
* Running time: 40 seeds, three arms, under two minutes per topology on four workers; 1,000 seeds about 40 minutes per topology.
