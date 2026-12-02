# CYBERANIMA-1, run 8: corrected stuck-versus-switched analysis for digit 9 (pre-registered)

**Status:** written after run 7 (79b9130) and after the articulation of the line's progress, before any run 8 result. Fresh seeds throughout (63001 onward for the test, 64001 onward for the gate). The engine and the run 7 recording are unchanged.

## 1. Question

Digit-9 harvests match the partner's most recent focus in their zone either by **sticking** (the recipient's focus did not change) or by **switching** (it changed). Does the feed-induced focus-following of digit 9 come from switching onto the partner's channel (an active answer), or from sticking (persistence that coincides with the partner's channel)?

## 2. Design (fixed)

- **Seeds:** P = 63001 + 2r and Q = 63002 + 2r, r = 0 to 127 (128 replicates).
- **Conditions:** live and uncued, dose 1, the run 7 recording (`runb7_engine.run7`, unchanged).
- **Recipient events:** Q's digit-9 decisions that were not silent and had no intent countdown. Stuck means the focus after the decision equals the focus before it. Switched means it differs.

## 3. Measure

For each mode and group g in {stuck, switched}, the hit rate of Q's group-g events against P's most recent focus in the same zone during the previous interval, minus the mean hit rate of the same events against the other replicates' partners (same mode). This is the corrected rate C(g, mode, r).

## 4. Gate 4 (null calibration of the two groups)

- **Design:** 64 fresh isolated pairs (uncued), seeds 64001 + 2r and 64002 + 2r.
- **Criterion, applied to each group:** |mean| < 0.0005 and |t| < 2. If either group fails, no test is run and the failure is reported.

## 5. Primary test

Difference-in-differences:

D(r) = [C(switched, live, r) − C(stuck, live, r)] − [C(switched, uncued, r) − C(stuck, uncued, r)]

One-sided paired test that mean(D) > 0 at alpha = 0.05 (normal approximation). D > 0 means the feed-induced component of digit-9 matching is carried by switching.

**Exclusion (fixed here):** replicates with fewer than 50 eligible events in any group of any mode are excluded from the primary test, and their number is reported.

## 6. Secondary (reported, not gating)

- Within live: C(switched) − C(stuck). Within uncued: the same difference.
- Live minus uncued, for each group separately.
- The share of replicates with D > 0, and the group sizes (minimum, median).

## 7. Validity and void rules

- **Determinism:** live replicate 0 is repeated and the harvest and focus arrays must match. This runs first.
- **Gate 4** as in section 4.
- The run is void if determinism or Gate 4 fails.

## 8. Decision

- "Digit-9 matches are carried by switching onto the partner's channel" if the primary test is significant with mean(D) > 0.
- Otherwise: "carried by sticking, or not separable at this sample", and reported as "not established", never as "absent".

## 9. Not in this run

The reverse direction, digits other than 9, doses other than 1, and any claim about the Outside.

## Amendment A1 (written after Gate 4 failed; before any placebo gate or test run)

- **What happened.** Gate 4 (64 isolated pairs, seeds 64001 onward) failed its absolute criterion for both groups. The stuck mean was +0.00247 (t 1.05) and the switched mean was −0.00137 (t −0.89), against |mean| < 0.0005. At 64 pairs the standard errors are about 0.0024 and 0.0015, several times the criterion, so the criterion could not separate bias from noise at this sample size. The error was mine: I set the criterion without computing the standard error of the group-level measure. The failing record is kept (`gate4_b8.json`). No test was run.
- **Change.** The primary statistic is a difference in differences, D. D cancels any bias common to the two groups within a mode, so the gate should calibrate D itself, at the test's sample size. Gate 4 is replaced by a **placebo gate (Gate 4′)**. Each replicate has two independent uncued arms: arm A (seeds 65001 + 2r and 65002 + 2r) plays the role of live, and arm B (seeds 66001 + 2r and 66002 + 2r) plays the role of uncued, for r = 0 to 127. D_placebo is computed exactly as the primary. The gate passes if the two-sided one-sample t-test on D_placebo does not reject at 0.05 (|t| < 1.96), which controls the test's false-positive rate under no coupling.
- **Unchanged.** The primary test and its one-sided criterion, the test seeds (63001 onward, not yet used), and the exclusion rule for small groups.
- **Why this is not tuning.** The statistic is the primary itself, the placebo measures its size directly, and the sample size is the test's. This amendment is committed before the placebo gate is run.
