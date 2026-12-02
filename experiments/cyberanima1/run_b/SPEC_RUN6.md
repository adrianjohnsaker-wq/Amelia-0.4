# CYBERANIMA-1, run 6: population and survival check; focus-rule subgroup check (pre-registered)

**Status:** written after run 5 (591e493), before any run 6 result. Same channel (field feed, dose 1), same measure and null as run 4. New seeds throughout (60001 onward for the test, 61001 onward for the calibration).

## 1. Questions

- **Q1 (population).** Does the live feed change the living population, its births and deaths, and the composition of the digits it executes?
- **Q2 (mechanism).** Is the focus-following effect concentrated in recipient harvests executed with digits 6, 7 or 9? Those are the digits the focus rule responds to: digit 6 takes the richest channel of the zone, digit 7 repeats the last successful channel, and digit 9 switches only when the stock is low.

**Operational definition of "carrier".** The focus rule acts on the digit an agent is executing when it forages (the event field `digit`). A carrier is therefore a harvest executed with digit 6, 7 or 9. Genome-level carriage (any occurrence of these digits in a genome) is not used, because it would be near-universal.

## 2. Design (fixed)

- **Test seeds:** P = 60001 + 2r, Q = 60002 + 2r, r = 0 to 63 (64 replicates).
- **Conditions:** live (dose 1) and uncued, on the same seeds.
- **Recorded per world and interval:** living agents at the end of the interval; births; deaths by cause; every forage event (zone, focus, intake, digit).
- **Groups:** group A is the harvests with digit in {6, 7, 9}; group B is all other digits (0 to 5 and 8).
- **Measure and null:** run 4's focus-following hit rate, applied within each group. Partners are the other world's last focus per zone in the previous interval, and the null is the cross-replicate partner within the same condition.

## 3. Gate 3 (subgroup null calibration, run before the test)

- **Design:** 64 fresh isolated pairs (uncued), seeds 61001 + 2r and 61002 + 2r.
- **Criterion (run 4's Gate 2, applied to each group):** |mean| < 0.0005 and |t| < 2, for group A and for group B. If either group fails, no test is run and the failure is reported.

## 4. Primary tests (Holm across three; alpha = 0.05)

- **S1, population (two-sided).** Per replicate, the mean living population over intervals, averaged over the two worlds. Live minus uncued, paired t-test.
- **S3, composition (two-sided).** Per replicate, the share of all harvests (both worlds) executed with digits 6, 7 or 9. Live minus uncued, paired t-test.
- **M1, mechanism (one-sided).** Per replicate, the forward effect in group A minus the forward effect in group B, each measured as live minus uncued. One-sided test that the mean is greater than 0.
- **Holm.** The smallest p is compared with 0.05/3, the next with 0.05/2, and the last with 0.05.

## 5. Secondary (reported, not gating)

- Births, and deaths by cause (starvation, senescence, meltdown, and any other cause), live minus uncued.
- The forward effect for digits 6, 7 and 9 taken separately (descriptive).
- Mean intake per harvest by group and condition.

## 6. Validity and void rules

- **Determinism:** live replicate 0 is repeated; the arrays must match. This runs first.
- **Bookkeeping:** in every interval, the change in living agents must equal births minus deaths, in each world.
- **Invariants:** acts equal forage events; digits 0 to 9; zones 0 to 9; focus 0 to 2; intake non-negative.
- The run is void if determinism, bookkeeping or invariants fail, or if Gate 3 fails. Otherwise a result that is not significant is reported as "not established", never as "absent".

## 7. Expectations (not tests)

From the focus rule, digits 6 and 7 are expected to carry the mechanism. Digit 9 keeps its focus unless the stock is low, so it may not follow the partner. These expectations shape the descriptives only.

## 8. Not in this run

Genome-level carriage, the reverse direction, the delayed feed, and doses other than 1.

## Amendment A1 (written after the smoke check, before any determinism, Gate 3 or test run)

- **What the smoke check showed.** The bookkeeping identity failed in interval 1 of every world. In interval 1 the engine emits births for the initial population: a world created with 36 agents has 38 births in its first interval, and its living count goes from 36 to 38. The identity is exact from interval 2 onward. Over 200 intervals, in both modes and both worlds, no interval from 2 onward mismatched.
- **Change.** The bookkeeping check runs over intervals 2 to K. Interval 1 is start-up, and the living count at its end is the baseline. No other rule changes, and no measured quantity changes.
