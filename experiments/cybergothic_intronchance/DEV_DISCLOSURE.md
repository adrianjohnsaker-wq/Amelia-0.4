# INTRON-CHANCE-1 development run (disclosed, not confirmatory)

Written 17 December 2026, before the registration was sealed.

* Seeds 189099901 to 189099908 (8), all four parser modes. Output `dev/dev_189099901.json.xz` (SHA-256 `6630c70c1198127cfdcb950dcd817a33d173ea530826e3c0a58d3bf2cd8f2e83`), analysis `dev/dev_analysis.json`. Excluded from the cohort.
* **The direction of the answer was seen.** In the 8 populations the number of intron-creating point mutations was close to the number expected from uniform mutation in every mode (self 32 observed, 30.2 expected; literal 27, 22.3), and 6 of 8 'self' and 7 of 8 'literal' populations formed at least one. The self-minus-literal difference in the fraction of living hosts with an intron was +0.10 [-0.05, +0.23] (n = 8). This registration is not blind to that.
* A fraction of founders already carries an intron at the fork (about 1.4% of hosts in these 8).
* The gate (`regress_chance.py`) passed: the loop reproduces `digit_study.run_seed` event-log hashes in all four modes on three seeds.
