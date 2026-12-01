# NDAX-1 Stage 1c — Report (viability × core, seeds 3000–3049)

Registration: `REGISTRATION_1c.md`, sealed (`SEALED_REGISTRATION_1c_SHA.txt`, `03a9e7bb…`). Calibration: `stage1c/CALIBRATION_RULE.md`, pilot seeds 3900–3903. 500 runs (10 cells × 50 seeds). Analysis: `analyze_1c.py` → `results/stage1c/analysis.json`.

## Abstract

In this substrate, the Numogram core **selects which connection attempts occur, but does not generate better amalgamations.** Stage 1b shows the core lowers the acceptance rate relative to a shuffled core (H2-reverse, p = 0.0001), so its arithmetic is causally load-bearing at the selection layer. Stage 1c shows it is null at the quality layer at depth-1 composition: with viability filters that cut yield 4–8×, the true core's yield per accepted connection does not differ from the shuffled core's. **The 1c ceiling is a true-to-shuffled yield ratio of 1.02 at the strict activation arm (95% CI 0.986–1.051).** Effects of 2% or less are not excluded at that arm, and this is the honest upper bound on any quality advantage the 1c design can detect.

Together, these support a scoping result: the alliance is best read as disjunctive synthesis (the numogram distributes flow and shapes which couplings are attempted), not as a generator that improves what flow produces. The connective work belongs to the desire controller; conjunctive consolidation proceeds at a fixed yield set by the composition rule. This result stands on its own, whether or not a depth-2 pilot is run.

## Correction: composition depth in Stages 1b–1c

Earlier documents, including `REGISTRATION_1c.md`, label the Stage 1b–1c substrate "depth 1." That is wrong. The substrate is **uncapped** in composition depth: a composite's parents may be any earlier entry, including composites. Realised depth in a six-seed sample (moderate viability, true core, active α = 2) reached 241, with about 12 800 creations per run. A genuine depth-1 cap (primitive-only parents) would reduce the pool to 66 pairs and cannot reproduce Stage 1b. This report therefore describes Stages 1b–1c as uncapped. The sealed registrations are not edited; this correction is the record.

## Key test: the viability × core interaction

The registered key test asked whether the true core outperforms the shuffled core at the strict arms. It does not reach significance, and the point estimates are small.

| Arm | Yield true | Yield shuffled | True / shuffled (95% CI) | Interaction I_L (Holm p) |
|---|---|---|---|---|
| moderate | 0.0994 | 0.0995 | 0.997 (0.987–1.007) | — |
| act_strict | 0.0120 | 0.0118 | 1.018 (0.986–1.051) | +0.021 (0.77) |
| act_lax | 0.1191 | 0.1194 | 0.997 (0.987–1.007) | −0.001 (1.00) |
| aff_strict | 0.0237 | 0.0235 | 1.008 (0.983–1.034) | +0.010 (0.98) |
| aff_lax | 0.0994 | 0.0995 | identical to moderate (check passed) | 0 |

The strict interactions point in the predicted direction (positive), but neither is significant, and both CIs include zero. Lax and moderate arms show true ≈ shuffled, as predicted.

## The filter bites

This matters for reading the null. The flat result is not an artefact of a filter that does nothing.

- **Activation strict** passes 8.7% of creations (moderate: 84.4%). Yield falls from 0.099 to 0.012, about 8-fold.
- **Affordance strict** passes 26.2% of creations. Yield falls from 0.099 to 0.024, about 4-fold.
- **Lax arms** pass essentially everything and leave yield unchanged.

Viability is a steep selector of which amalgamations count. The core makes no measurable difference to what it selects.

## Other checks

- Acceptance is identical across all viability arms within each core, so the rate-model baseline is valid.
- The moderate arm reproduces Stage 1b (yield 0.099 vs 0.100–0.104).
- aff_lax equals moderate exactly (maximum absolute difference 0.0), as predicted.

## Limits

- Composition is uncapped in depth, so 1c says nothing about bounded-depth recursion. The depth-2 question is the subject of Stage 2a.
- Calibration used a four-seed pilot and one extension per axis. The extended strict arms were not re-calibrated.
- The 2% ceiling is the 1c limit, not a target. It is not powered for, and detecting an effect that small would not bear on the strong claim.
