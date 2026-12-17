# LOOP-1 development runs (disclosed, unsealed, excluded from the cohort)

Seeds `186399901` to `186399924` (all LOOP-1 development), plus the earlier long-loop pilot seeds `186299901` to `186299924` (`PILOT_DISCLOSURE.md`), which are also excluded.
**The development runs showed the direction of several answers. The registration is not blind to them.**

| File | Rows | Purpose |
|---|---|---|
| `dev/dev1.json.xz`, `dev/dev1_analysis.json` | 24 seeds, S0 0.6 to 1.6, canonical, random closed and open | First end-to-end run of the runner (native, expenditure only, loop and cost-matched replay) and of the analysis. Took 10.5 minutes. |
| `dev/dev2_low.py`, `dev/dev2_low.json.xz` | 24 seeds, S0 0 to 0.5 | Where the strong loop's S50 lies. |
| `dev/dev3.json.xz`, `dev/dev3_analysis.json` | 6 seeds, the registered grid | Pipeline test of the registered runner and analysis. The 48-row replay audit gave 0 mismatches. |

## What the development runs showed

* **The strong loop leaves the original grid.** At LAM = 0.1 survival was 0.62 at S0 = 0.6 on the Numogram (S50 below the 0.6 to 1.6 grid), so the registered grid starts at 0.3. At S0 = 0.2 and below every world died; at 0.3, 0.08; at 0.4, 0.38; at 0.5, 0.62 (Numogram, 24 seeds). With one exit the strong loop's S50 is about 0.5 to 0.6.
* **Survival is not monotone at the strong loop** (Numogram, LAM = 0.1: 0.62, 0.58, 0.54, 0.62, 0.75, 0.71 from S0 = 0.6 to 1.1), which is why S50 comes from an isotonic fit (as in SOLAR-1) and a plateau is possible.
* **The replay matches the loop.** Survival in the cost-matched replay was within a few worlds of the loop's at every S0 (for example Numogram, LAM = 0.01: 0.46, 0.46, 0.79 against 0.54, 0.50, 0.79 at S0 = 1.0, 1.1, 1.2). The feedback claims (F) were therefore expected to be inconclusive.
* **Expenditure only** moved S50 by +0.1 (Numogram) and +0.045 (one exit) in the 6-seed pipeline run, and by −0.003 (Numogram) and +0.046 (one exit) in the 24-seed run: small and not clearly different from zero.
* **Warp share of capture.** With the Warp closed and LAM = 0.01 the Warp zones held about 0.8 of the capture in the worlds that persisted; with one exit about 0.2, which is the uniform share.
* **Cap.** No cell came near the cap (largest near-cap fraction 0.0 in the development grids; the strong loop with one exit reaches about 900 agents).

## Decisions fixed by the development runs

The S0 grid (0.3 to 1.6, twelve values), dropping the random closed arm from the registered cohort (it is not in any claim and costs a third of the run), LAM in {0.01, 0.1}, 96 seeds, and the pooled Warp-share definition.
