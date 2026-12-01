# NDAX-1 Stage 1b — Report (confirmatory run, seeds 2000–2049)

Registration: `REGISTRATION_1b.md`, sealed (`SEALED_REGISTRATION_1b_SHA.txt`, `7ee50fe9…`). 1 000 runs (20 cells × 50 seeds). Analysis: `analyze.py` → `results/stage1b/analysis.json`.

**Substrate gate: passed.** Minimum distinct-feature fraction 0.978; 0 runs below 0.5. Core-independence control: 0 mismatches for off/deficit/random.

## Registered verdicts (as computed)

| Hypothesis | Result | Verdict |
|---|---|---|
| H1 — active α=2 (true) > each control, IA per 10⁵ steps | active 6 612 vs off 3 020 / deficit 5 041 / random 5 152; Holm p = 0.0003 for all three | PASS (raw) |
| H2 — true core > shuffled core (α=2) | shuffled exceeds true by 684 (p = 0.0001); the registered direction is reversed | FAIL |
| H2 (ablated) | ablated exceeds true by 174 (p = 0.0001) | FAIL |
| H3 — active > deficit-only (α=2) | +1 571, p = 0.0001 | PASS (raw) |
| Dose-response over α | per-seed ρ = 1.0 for all 50 seeds, p = 0.0001 | supported (raw) |
| H5 — transfer gain | all |gains| < 0.25 unseen targets, p ≥ 0.25 | FAIL (underpowered, as registered) |
| H4 | not tested | — |

## What the raw PASS verdicts do and do not show

The amalgamation rate **per accepted connection is the same in every condition**:

| Cell | Accepts | IA | IA per accept |
|---|---|---|---|
| desire-off | 6 004 | 604 | 0.1006 |
| deficit-only | 10 019 | 1 008 | 0.1006 |
| random | 10 005 | 1 030 | 0.1030 |
| active α=1 | 9 984 | 1 029 | 0.1030 |
| active α=2 | 12 779 | 1 322 | 0.1035 |
| active α=4 | 16 923 | 1 750 | 0.1034 |
| active α=2, shuffled | 14 113 | 1 459 | 0.1034 |
| active α=2, ablated | 13 147 | 1 357 | 0.1032 |

Amalgamations scale almost exactly with accepted connections. The H1 and H3 advantages come from the active controller accepting more connections (mean acceptance probability 0.64 at α=2 vs 0.30 off, 0.50 deficit and random). The registered rate-matched model (negative-binomial, `log(accepts)` covariate) points the same way: once acceptance is controlled, the condition IRRs are 0.91 (off), 0.95 (deficit) and 0.98 (random), all close to 1. The covariate's CI and p-value came out NaN in the fit, so these are point estimates only and the rate-matched test is not conclusive by itself. The mechanism is clear enough, though: the agents are not more productive per connection.

**So the registered H1 and H3 PASS verdicts do not support the claim that desire increases creative production per connection.** They support the narrower claim that the positive-desire controller increases the rate of connection, and through it the number of amalgamations.

## H2 (Numogram specificity): reversed, not supported

The shuffled core produces more connections (14 113 vs 12 779) and more amalgamations than the true core, and this is significant. Per accepted connection, the cores are identical (0.1034 vs 0.1035). The difference is that the shuffled core keeps routing among more zones (routing entropy 3.18 vs 0.97 bits; syzygy coupling 0.09 vs 0.71), which keeps the modulation N higher on average (mean acceptance 0.71 vs 0.64). The Numogram's syzygy-dominated routing makes the agent visit low-modulation zones more often, and that costs connection rate.

This is a mechanistic observation, not a rescue of the hypothesis. The registered claim (the true Numogram arithmetic outperforms a matched shuffle) is falsified in this substrate. The reverse effect is real and reproducible across seeds.

## H5 (transfer)

Transfer gains are near zero for all conditions (|mean| < 0.25 unseen targets, p ≥ 0.25). At R = 0.07 the trained and fresh workspaces each reach about one unseen target. H5 is underpowered, as registered, and says nothing about creative transfer.

## Interpretation

1. **The substrate now produces diverse, novel, viable composites** (98% distinct features; about 3 800 novel and 3 150 viable-novel creations per run at α=2). Stage 1's saturation defect is fixed.
2. **Output is governed by acceptance, not desire.** Amalgamations are a near-constant ~10% of accepted connections in every condition, so the controller changes how often connections happen, not how productive each one is.
3. **The Numogram core does not add creative value in this substrate.** Its syzygy-dominated routing lowers acceptance relative to a shuffled core, and the per-connection yield is the same.
4. **The strong claim fails in its registered form.** Positive desire increases throughput of amalgamations. It does not increase the viability or interest of each amalgamation, and the Numogram-specific arithmetic is not load-bearing.

## Limitations

- Single world size (N_PRIM = 12, D = 4, 20 000 steps). Results may depend on these.
- The rate-matched NB fit returned NaN for the CIs and p-values. A better-conditioned rate-matched estimator (e.g., per-seed regression of IA on accepts, or Poisson with offset) is needed before stating the adjusted effect precisely.
- Stage 2 (volatile/stable ecologies, H4, energy cost, lesions) is not run.
- Mediation (D_pos + N → connection → amalgamation) is not run; it needs per-event logs.

## Files

- `results/stage1b/runs.jsonl`: 1 000 rows.
- `results/stage1b/analysis.json`: all tests.
- `pilot_1b/`: pilot seeds 1–4 (used only for the substrate gate and R_HIT rule).
