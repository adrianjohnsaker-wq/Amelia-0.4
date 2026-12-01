# WHEELER-1L: correction of the degenerate windows (post hoc, 1 December 2026)

**Status.** A post hoc recomputation, not a registered result. The exclusions were chosen after the per-window values were read (but before any p-value was computed on them). WHEELER-1L's recorded reading stands as recorded: "NO ACCORD BEYOND CHANCE".

## The fault

`readings()` in `experiments/live-amelia/wheeler1l/wheeler1l.ts` (Orange line) returns **A = 1** for a window with no steps, because zero occupancy has zero entropy. Its B is 0 by the same rule. Window 29 has 0 steps. Window 28 has 15 steps, and it also reads A = 1, B = 0, because all of its steps fall in one syzygy. Both entered the standardised contrasts as maximally definite. Their zA values are the largest in the study, and window 29's choice is interference, so it pulled W2 down.

## The recomputation

The same exact sign-flip test (meet-in-the-middle over all sign patterns), applied to the recorded per-window values read from the database. Reproduced first: all 48 windows give W1 p = 0.312830, W2 p = 0.032934, W3 p = 0.823812, r(A, B) = −0.50, matching the database.

| Windows included | Windows | W1 p (primary, as recorded) | W2 p (path reading) | W3 p | r(A, B) | W2 clears Holm 0.025 |
|---|---|---|---|---|---|---|
| All 48 (as recorded) | 48 | 0.3128 | 0.0329 | 0.8238 | −0.50 | no |
| Excluding window 29 (empty) | 47 | 0.0442 | 0.0007 | 0.6204 | −0.29 | yes |
| Excluding windows 28 and 29 (15 and 0 steps) | 46 | 0.0571 | 0.0006 | 0.8906 | +0.29 | yes |

## What this means

- The correction points to a **stronger W2**: the path reading's p falls from 0.033 to about 0.0006 once the degenerate windows are out, and it would clear the Holm threshold.
- **W1 depends on the 15-step window.** Excluding only the empty window, W1 p = 0.044. Excluding both, it is 0.057. Which is right is a judgement about whether a 15-step window has a meaningful A. The recorded and corrected values are both reported here.
- Under WHEELER-1L's registered rule the reading would change only if the exclusion had been part of the registration. It was not, so the recorded reading stands.
- The correction does not confirm the accord. It is a re-analysis of the same data, with exclusions chosen after seeing the windows. **WHEELER-2 is the test**: the same path statistic (W2), on new windows, with the exclusion rule registered before the data.

## Files

- `wheeler1l_per_window_from_db.json`: the per-window values (steps, A, B, choice) read from `amelia_wheeler1l_runs`, id `analysis`, read-only, with the query and the recorded p-values.
- `recompute_wheeler1l.mjs`: the recomputation. `recompute_wheeler1l.output.json`: its output.
