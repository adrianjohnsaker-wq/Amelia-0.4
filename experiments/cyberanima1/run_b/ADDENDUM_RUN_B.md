# CYBERANIMA-1, run 2: exploratory addendum (post hoc)

Written from the JSON files after the test result was read. **Not part of the verdict** (`RESULTS_RUN_B.md`). It informs the next design.

## A. Forward corrected gain against the isolated pair

The isolated pair has no deliveries in either direction, with the test seeds. It is the cleanest null available here.

| mode | mean corrected (bits/action) | t vs 0 | replicates > 0 |
|---|---|---|---|
| live | +0.000328 | +2.81 | 24/32 |
| delayed | +0.000284 | +2.37 | 23/32 |
| shuffled | +0.000232 | +1.85 | 20/32 |
| uncued | +0.000233 | +1.74 | 20/32 |
| isolated (no deliveries) | +0.000146 | +1.05 | 16/32 |

## B. Paired live minus control (forward), the only contrasts the rule is about

| contrast | mean difference (bits/action) | t | live higher in |
|---|---|---|---|
| live minus delayed | +0.000044 | +0.33 | 15/32 |
| live minus shuffled | +0.000097 | +0.74 | 18/32 |
| live minus uncued | +0.000095 | +0.61 | 22/32 |

## C. Flag counts against the null rate 1/21 (one-sided binomial p, uncorrected)

| mode | forward flagged | p | reverse flagged | p |
|---|---|---|---|---|
| live | 2/32 | 0.454 | 2/32 | 0.454 |
| delayed | 5/32 | 0.017 | 3/32 | 0.194 |
| shuffled | 3/32 | 0.194 | 2/32 | 0.454 |
| uncued | 3/32 | 0.194 | 1/32 | 0.790 |
| isolated | 2/32 | 0.454 | 2/32 | 0.454 |

Eight tests in total (four modes, two directions) plus the isolated pair. The delayed forward count is nominal only: it does not survive a correction for eight tests.

## D. Scale of the engine contrast against the synthetic dose sweep

Synthetic dose sweep (live, forward): PC 0.02: +0.0018 bits/action (5/8 flagged), PC 0.05: +0.0097 bits/action (8/8 flagged), PC 0.1: +0.0351 bits/action (8/8 flagged), PC 0.2: +0.1033 bits/action (8/8 flagged).

Engine live minus uncued, forward mean: +0.000095 bits/action. The smallest synthetic dose tested (PC 0.02) gives about 19 times this contrast. Any engine contingency of the size of the 2% synthetic copy would have been visible in most replicates; the engine's contrast is far below that.

## E. Design observations (for the next design, not for this verdict)

- In every mode, Q's corpses still reach P (the pilot's `deliver(P, cq)` runs unconditionally). The forward partner may therefore echo Q. The isolated baseline is the reference: the uncued mode sits above it by less than the replicate noise (standard error about 0.00013 for each mean), so the echo is neither established nor ruled out.
- DESIGN.md describes the uncued mode as "P does not receive Q's emission, only the reverse". The pilot, and run 2's SPEC section 7, cut the P-to-Q deliveries instead (the question is whether Q answers P). The two readings disagree; the next design must choose one and state it.
- The delayed control was meant to be a clean null (lag beyond the window). Its forward count (5 of 32, nominal p about 0.02) suggests it is not; a lag sweep is the next check.
