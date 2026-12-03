# Amendment 4 residual-clock estimand: stratum gate at N = 400 000

Recorded after `AMENDMENT_WALKER_4.md` (commit 15febe71). This is a count of the data. The estimand was not run: the gate failed, so under the registered rule the result is not resolvable.

## Gate (as registered in Amendment 4)

Excluded rows (cells whose pooled rare-clock group is under 50 rows) must total ≤ 1% of all rows.

## Counts (full N, transition rows)

| Condition | Rows | Rare clock strata (cell × clock < 50) | Cells excluded | Excluded rows | Excluded fraction | Gate (≤ 1%) |
|---|---|---|---|---|---|---|
| Primary (κ = 1, amp 1.0), s1 | 7 277 087 | 36 | 36 | 218 577 | 3.00% | **fail** |
| Control (κ = 0, amp 1.0), s0 | 7 452 025 | 36 | 36 | 215 723 | 2.89% | **fail** |

## Result

The Amendment 4 gate fails for both the primary and the control. About 3% of rows sit in cells whose rare-clock states cannot be pooled to 50 rows. This exclusion is per cell and removes every row of the cell, not just the rare ones. The registered tolerance is 1%.

Under the registered rule the residual-clock estimand is **not resolvable** at this precision. It is not reported as a null. The estimand was not computed on the retained rows, and no M*, I* or p is reported.

Amendments 3 and 4 both fail their gates, so the residual-clock track ends here unless a new design is registered before any further run.

## Disclosure

- The Amendment 4 cell was chosen after the coarse-cell failure, and its 1% tolerance was fixed in the same amendment. Both are recorded there.
- The control's exclusion rate (2.9%) is close to the primary's (3.0%). The failure is structural to the cell, not specific to the amplitude-1.0 primary.
