# Net-sink accounting check (exploratory, unregistered)

Written 17 December 2026. Script `decompose.py`, input `wiring_reduced.json` (the public reduced LIFETIME-6 wiring data, SHA-256 `9408fb40c10f7d86cf7d18e7853fb930421853884eca8c448e071ceba494981f`; 64 seeds x 3 graphs x 4 supply schedules x 2 mirrors = 1,536 worlds), output `decompose_output.json`.

## What was asked, and what this can and cannot do

The reviewer's point: the paper's expenditure result (R1, fast reversal of supply raises the modelled net sink rate) may be mechanical, a restatement of something the model fixes. A **decomposition by ledger entry** (metabolism, sensing fees, action costs, shrapnel) needs the LIFETIME-5 accounting module (`expenditure.py`). It is in the sealed LIFETIME-6 source, which is in the disabled `Amelia---Orange` repository and is not in this repository or in the public follow-up bundle. **That decomposition has not been done.** What the public reduced data allow is an accounting check by covariate, below.

## Result

Across worlds the modelled net sink rate per 1,000 agent-time is tied to turnover. Its correlation with fission births is **-0.86** (canonical closed), -0.81 (random closed) and -0.87 (random open); with mean positive energy it is +0.72, +0.75 and +0.74; with living population at the horizon -0.57, -0.44 and -0.69.

The paper's contrast is P2 minus the mean of P48 and STABLE. In these 64 seeds it is small and uncertain in net sink (+1.8 [-14.0, +16.8] canonical, +12.4 [-4.5, +30.0] random closed, +13.8 [-1.8, +29.5] random open), while P2 had 12.9, 17.0 and 30.5 fewer fission births. A paired-difference regression of the net-sink contrast on the fission-birth contrast gives:

| graph | raw | adjusted for fission births | adjusted for fission births and mean energy |
|---|---|---|---|
| canonical closed | +1.8 [-14.0, +16.8] | **-17.2 [-26.0, -8.5]** | -17.1 [-26.0, -8.8] |
| random closed | +12.4 [-4.5, +30.0] | **-17.8 [-30.4, -5.0]** | -21.5 [-33.0, -10.3] |
| random open | +13.8 [-1.8, +29.5] | **-18.2 [-25.1, -10.4]** | -13.3 [-19.5, -5.9] |

Net-sink units are per 1,000 agent-time; intervals are 95% seed-cluster percentile intervals (4,000 resamples). The slope on fission births is about -1.0 to -1.8 net-sink units per birth.

## Reading

* In this cohort, the difference in modelled net sink between fast reversal and the steadier schedules is **not separable from the difference in fission births**: fission births alone have a large negative association with net sink rate, and once that is held at the schedule difference the sign of the P2 contrast reverses in all three graphs. At the least, the R1 result should not be described as a separate expenditure effect of fast reversal.
* Fission births are an outcome of the schedule, a mediator, not a nuisance covariate. The adjustment is an accounting decomposition and not an estimate of a direct effect of the schedule. It is also fitted on 64 seed clusters with a linear form, and the raw contrast here is a small, uncertain subset of the 1,024-seed cohort's R1 (+5.23 for canonical).
* It does not say what in the ledger makes net sink fall with fission. Fission passes 42% of a parent's energy to a child and the paper treats it as an internal transfer; the reversal of sign suggests net sink per agent-time is mostly a population-structure (age, turnover) quantity. A ledger-entry decomposition is the test; it is pending.

## Pending

* Ledger-entry decomposition on the LIFETIME-5 engine, when `expenditure.py` is restored (GitHub appeal unanswered), or on a rebuilt accounting module validated against the reduced data.
* A registered version, on the 1,024-seed cohort's seed-level data, if those become available.
