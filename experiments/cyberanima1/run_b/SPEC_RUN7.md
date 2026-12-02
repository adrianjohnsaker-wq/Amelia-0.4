# CYBERANIMA-1, run 7: density check (shuffled and delayed controls) and digit-9 rule check (pre-registered)

**Status:** written after run 6 (c2f98b6), before any run 7 result. Same channel (field feed, dose 1), same measure and cross-replicate null. New seeds 62001 onward. The instrumentation records each forage decision and does not change the dynamics.

## 1. Questions

- **Q1 (density).** The focus effect could be driven by population density rather than by the timing of the feed. Run 6 showed that the live population is about seven times the uncued population. Do the timing controls (shuffled and delayed feeds) have the same population as live? If they do, does the focus effect still separate live from them?
- **Q2 (digit-9 rule).** The engine's digit-9 rule is: `focus = (before + 1) % 3 if field[zone][before] < 0.04 else before` (`assemblage.py`, forage). Does it switch exactly when the stock it reads is below 0.04? And does the feed make digit-9 agents stick more often, since it raises stocks?

## 2. Design (fixed)

- **Seeds:** P = 62001 + 2r and Q = 62002 + 2r, r = 0 to 63 (64 replicates).
- **Modes (dose 1):** live (both directions fed); uncued (no feeds); shuffled (both directions fed from a random earlier interval of the same replicate's live run, RNG `Random(7 + r)`); delayed (both directions fed from the same replicate's live run, 20 intervals earlier).
- **Recorded per world and interval:** living agents at the end of the interval; births; deaths by cause; every forage decision (digit, focus before the decision, stock read by the rule, intent countdown, focus after, zone, silent flag); every field harvest (zone, focus, intake, digit).
- **Invariants:** each forage decision yields one field harvest; the harvest focus equals the focus after the decision; bookkeeping from interval 2 (run 6, Amendment A1); digits, zones, foci in range.

## 3. Questions tested

**Q1.** Population equivalence (TOST) with margin 10% of the mean live population:

- **E1:** shuffled against live.
- **E2:** delayed against live.

Focus differences (one-sided paired tests on the corrected forward effect, which is the hit rate minus its cross-replicate null):

- **F1:** live minus shuffled, greater than 0.
- **F2:** live minus delayed, greater than 0.
- **P3:** within the live condition, the correlation across replicates between the mean living population and the corrected live effect, one-sided Fisher test that r is greater than 0.

**Q2.** Among digit-9 decisions that were not silent and had no intent countdown (so the rule's output is final):

- **R1 (rule check).** The number of violations of "switch iff stock below 0.04". Expected: zero, in every mode. A violation means the rule as written does not describe the engine, and is reported as such.
- **R2 (sticking).** Per replicate, the share of such decisions that stuck (the focus did not change), live minus uncued, one-sided greater than 0.
- **Descriptive.** The switch rate by stock band in each mode; the stock quantiles at decisions; and the focus-following hit rate of digit-9 decisions split into stuck and switched, in live and uncued.

## 4. Decision rules

- **Holm** across F1, F2, P3 and R2 (one-sided, alpha 0.05).
- **Density verdict.** If E1 is equivalent and F1 is significant after Holm, the shuffled control matches live in population and differs in focus: density does not explain the focus effect for that control. The same applies to E2 and F2. If an equivalence test fails, that control is not density-matched, and the density argument is not tested by it.
- **Rule verdict.** R1 must be zero. If it is not zero, the rule is reported as not matching the engine at the listed decisions.
- A result that is not significant is reported as "not established", never as "absent".

## 5. Validity and void rules

- Determinism: live replicate 0 is repeated and the arrays must match. This runs first.
- Bookkeeping and invariants, as in section 2. A failure voids the run.
- R1 does not void the run: a non-zero R1 is itself a finding about the rule.

## 6. Not in this run

Doses other than 1, the reverse direction, and genome-level carriage.
