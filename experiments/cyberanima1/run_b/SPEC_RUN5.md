# CYBERANIMA-1, run 5: delayed-feed control, intake check, and dose sweep (pre-registered)

**Status:** written after run 4's result (e5d3ed7), before any run 5 result. Same channel (field feed), same measure, and the same cross-replicate null as run 4. The null was calibrated by run 4's Gate 2 (64 fresh isolated pairs, Amendment A1), and that calibration carries over. New seeds throughout.

## 1. Questions

- **Q1, delayed control.** Does the focus-following effect depend on the timing of the partner's feed? Here the feed comes from the partner's harvests 20 intervals earlier.
- **Q2, intake check.** Does the feed raise the recipient's intake from the channel it was fed?
- **Q3, dose sweep.** Does the effect grow with the dose? Doses are multiples of the partner's own harvest intake: 0.25, 0.5, 1, 2 and 4.

## 2. Design (fixed)

- **Seeds:** P = 59001 + 2r and Q = 59002 + 2r, for r = 0 to 63 (64 replicates).
- **Conditions per replicate:** uncued (no feeds, run once); live at each dose d in {0.25, 0.5, 1, 2, 4}; delayed at dose 1 (both directions fed from the partner's harvests of interval k − 20, taken from the same replicate's live run at dose 1).
- **Intervals:** K = 2,000. The field cap is 2.5.
- **Measure and null:** run 4's focus-following hit rate, with the cross-replicate null taken within each condition (same condition, same interval index).
- **Forward effect:** the corrected forward hit rate, for recipient Q against partner P.

## 3. Primary tests (Holm correction across the three, one-sided, alpha 0.05)

- **P1 (Q1).** Per replicate, live(d = 1) minus delayed(d = 1), forward. One-sided paired test that the mean is greater than 0.
- **P2 (Q3).** Per replicate, the least-squares slope of (live(d) minus uncued) on log2(d) across the five doses. One-sided test that the mean slope is greater than 0.
- **P3 (Q2).** Per replicate, the fed-channel intake advantage in live(d = 1). A recipient harvest is in the fed channel if its focus equals the partner's last focus in the same zone during the previous interval. The advantage is the mean intake of fed-channel harvests minus the mean intake of other harvests in those zones. One-sided test that the mean is greater than 0.
- **Holm.** The smallest p is compared with 0.05/3, the next with 0.05/2, and the last with 0.05. Each test is reported as significant or not significant after correction.

## 4. Secondary (reported, not gating)

- The forward effect at every dose, and the dose-1 live effect on these new seeds (a replication of run 4's primary).
- The delayed forward effect in mean and in the count of replicates above zero.
- Mean intake by condition.

## 5. Validity and void rules

- **Determinism:** the live run at dose 1 for replicate 0 is repeated, and the arrays must match. This runs before the test.
- **Invariants, every run:** acts equal field-harvest events; zones 0 to 9; focus 0 to 2; intake non-negative.
- The run is void if the determinism check or any invariant fails. Otherwise, a result that is not significant is reported as "not established", never as "absent".

## 6. Not in this run

Shuffled feeds at other doses, the reverse direction, energy beyond intake, and the four-way I4 rule (which also needs the shuffled condition at each dose).
