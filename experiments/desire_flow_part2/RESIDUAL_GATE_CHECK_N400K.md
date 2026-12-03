# Residual-clock estimand: stratum gate check at N = 400 000

Recorded after Amendment 3 (`AMENDMENT_WALKER_3.md`, commit 7406b2a5). This is a count of the data, not a run of the estimand. No M*, I* or p-value was computed on the full data.

## Gate (as registered in Amendment 3)

Strata (cell, clock) with fewer than 50 items are pooled into a single rare code within their cell. The gate requires at least 50 items in every pooled stratum.

## Counts (full N, 40 chunks per condition, transitions per row)

Counts are transition rows. Rows are at least as many as distinct items, so a stratum with fewer than 50 rows also has fewer than 50 items. The check is therefore not stricter than the registered count and the result does not depend on the choice.

| Condition | Rows | Strata (cell × clock) | Strata < 50 | Rare pooled groups < 50 after within-cell pooling |
|---|---|---|---|---|
| Primary (κ = 1, amp 1.0), s1 | 7 277 087 | 328 | 6 | 6 of 6 (n = 1, 41, 41, 43, 45, 48) |
| Control (κ = 0, amp 1.0), s0 | — | — | 3 | 3 of 3 (n = 36, 43, 46) |

Cells: 91 non-empty cells; the smallest cell has 1 390 rows. The failing groups are rare clock states inside otherwise large cells, so the failure comes from the pooled groups, not from the cell sizes.

## Result

**The registered stratum gate fails** for both the primary and the control at N = 400 000. The within-cell pooling rule in Amendment 3 does not give every pooled group at least 50 items. The rule as written has no fallback for this case.

The estimand was not computed on the full data. Under the registered rule the residual analysis cannot be run as a valid test, and the gate failure is recorded here before any further action.

## Disclosure

- Before Amendment 3 was sealed, the residual estimand had been run on a 40 000-item subset (chunks 300000–330000, R = 20). Results there: control I = +1.1e-5 (null ±1.25e-4, p = 1.0); primary at amplitude 1.0 I = −2.1e-5 (p = 0.43). Amendment 3 describes the diagnostics but does not list these outcomes. They are listed here.
- Amendment 3 says pooled groups must reach 50 items, but its pooling rule does not enforce this. Changing the pooling rule now, after seeing these counts, would be a design change made to pass a gate. It is not made here.
