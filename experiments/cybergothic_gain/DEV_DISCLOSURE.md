# GAIN-1 development run (disclosed, not confirmatory)

Written 17 December 2026, before the registration was sealed.

* Seeds 190099901 to 190099912 (12), arms closed and open, g in {0, 0.5, 1.5, 4}, S in {0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.5, 3.0}, cap 1,500 (864 worlds, about 8 minutes on four workers). Output `dev/dev_190099901.json.xz` (SHA-256 `16d0803151155eb751376a27ac018f0d83a5f649a2cd37e304fe8b78700c77ec`). No world hit the cap. These seeds are excluded from the cohort. Earlier SOLAR-1 pilot runs at g in {0, 0.15, 0.5, 1.5, 4} (12 seeds, closed graph, S = 1.1) are also disclosed in `../cybergothic_solar/PILOT_DISCLOSURE.md`.
* Survival fraction (12 seeds, so each entry has a standard error of about 0.12):

| g | arm | 0.8 | 1.0 | 1.2 | 1.4 | 1.6 | 1.8 | 2.0 | 2.5 | 3.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | closed | 0.00 | 0.17 | 0.58 | 0.75 | 0.75 | 0.83 | 0.92 | 1.00 | 1.00 |
| 0 | open | 0.00 | 0.75 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 0.5 | closed | 0.00 | 0.08 | 0.50 | 0.58 | 1.00 | 0.92 | 0.83 | 1.00 | 1.00 |
| 0.5 | open | 0.00 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 1.5 | closed | 0.00 | 0.08 | 0.08 | 0.67 | 0.92 | 0.83 | 1.00 | 1.00 | 1.00 |
| 1.5 | open | 0.00 | 0.92 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 4 | closed | 0.00 | 0.00 | 0.25 | 0.42 | 0.75 | 0.83 | 1.00 | 1.00 | 1.00 |
| 4 | open | 0.00 | 0.58 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

* **The direction of the answer was seen.** The open-arm transition sits near S = 0.9 to 1.0 at every g; the closed-arm transition lies between about 1.2 and 1.5 and may move up with g, though not monotonically in 12 seeds. Closed arms at S >= 2.0 are near 1. The registered grid is therefore 0.8 to 2.0. This registration is not blind to that.
* The gate (`regress_gain.py`) passed: at g = 0.15 the GAIN-1 runner reproduces SOLAR-1 records byte-for-byte; g = 0 and g = 4 change the trajectory on every checked seed; at g = 0 the clock rate does not depend on heat.
