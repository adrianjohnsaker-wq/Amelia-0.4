# PLACEBO-1 development run (disclosed, not confirmatory)

Written 17 December 2026, before the registration was sealed.

* Seeds 187099901 to 187099912 (12), S = 0.8 to 1.6 (9 values), cap 1,500, arms closed, open, placebo_outside, placebo_entrance. Output `dev/dev_187099901.json.xz`
  (SHA-256 `d1f4acb000f7c29f8355ce2af549f1724727feaa8cc669215d1340ff0ee3c1dd`). These seeds are excluded from the confirmatory cohort. No world hit the cap.
* Survival fraction (12 seeds, so each entry has a standard error of about 0.12):

| arm | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 |
|---|---|---|---|---|---|---|---|---|---|
| closed | 0.00 | 0.00 | 0.08 | 0.17 | 0.25 | 0.58 | 0.92 | 0.83 | 0.83 |
| open | 0.00 | 0.33 | 0.75 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| placebo_outside | 0.00 | 0.08 | 0.08 | 0.25 | 0.42 | 0.42 | 0.58 | 0.75 | 0.92 |
| placebo_entrance | 0.00 | 0.00 | 0.17 | 0.33 | 0.42 | 0.75 | 0.58 | 0.83 | 0.83 |

* **The direction of the answer was seen**: both placebo arms look like the closed arm and unlike the open arm. This registration is not blind to that.
* `structural_audit` (256 graphs from seeds 604000 to 604255): outside swap has 66 to 82 legal candidates (mean 73.8), entrance swap 15 to 38 (mean 21.4); every placebo graph differs from its closed graph by exactly two gates, preserves in- and out-degrees and the loop set, and has no Warp exit (`dev/structural_audit.json`).
* Wall time: 432 worlds in about one minute on four workers.
