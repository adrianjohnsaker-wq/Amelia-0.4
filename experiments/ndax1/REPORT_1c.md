# NDAX-1 Stage 1c — Report (viability × core, seeds 3000–3049)

Registration: `REGISTRATION_1c.md`, sealed (`SEALED_REGISTRATION_1c_SHA.txt`, `03a9e7bb…`). Calibration: `stage1c/CALIBRATION_RULE.md`, pilot seeds 3900–3903. 500 runs (10 cells × 50 seeds). Analysis: `analyze_1c.py` → `results/stage1c/analysis.json`.

## Key test: FAIL

The predicted viability × core interaction is not supported. At the strict arms, the true core does not outperform the shuffled core on viable amalgamations per accepted connection.

| Arm | Yield true | Yield shuffled | True / shuffled (95% CI) | Interaction I_L (Holm p) |
|---|---|---|---|---|
| moderate | 0.0994 | 0.0995 | 0.997 (0.987–1.007) | — |
| act_strict | 0.0120 | 0.0118 | 1.018 (0.986–1.051) | +0.021 (0.77) |
| act_lax | 0.1191 | 0.1194 | 0.997 (0.987–1.007) | −0.001 (1.00) |
| aff_strict | 0.0237 | 0.0235 | 1.008 (0.983–1.034) | +0.010 (0.98) |
| aff_lax | 0.0994 | 0.0995 | identical to moderate (check passed) | 0 |

The two strict interactions point in the predicted direction (positive), but neither is significant and both CIs include zero.

## Predictions

- **Lax and moderate, true ≈ shuffled:** confirmed. All three CIs include 1.
- **Strict, true > shuffled:** not supported. Point estimates are positive (+1.8% and +0.8% ratio) with CIs that include 0 and 1.

## Did the viability filter bite?

Yes, strongly. This matters, because it rules out the reading that the flat result comes from a filter that does nothing.

- **Activation strict** passes 8.7% of creations (moderate: 84.4%). Yield drops from 0.099 to 0.012, about 8-fold.
- **Affordance strict** passes 26.2% of creations. Yield drops from 0.099 to 0.024, about 4-fold.
- **Lax arms** pass essentially everything and leave yield unchanged.

So viability is a steep selector of which amalgamations count. The core makes no difference to what gets selected.

## Other checks

- **Acceptance is identical across all viability arms within each core** (verified for true and shuffled). The rate-model baseline is therefore valid across Stage 1c cells.
- **The moderate arm matches Stage 1b** (yield 0.099 here vs 0.100–0.104 in 1b), which is consistent with the drift check.
- **aff_lax is identical to moderate** (maximum absolute difference 0.0), as predicted, since every pair already passes at AFF = 0.125.

## Interpretation

Combining Stages 1b and 1c:

1. Positive desire raises the acceptance rate of connections.
2. The true Numogram core lowers the acceptance rate relative to a shuffled core (Stage 1b).
3. Per-connection yield is flat across desire conditions and cores at moderate viability.
4. Viability is a real selector: strict thresholds cut yield 4–8 fold.
5. **The Numogram core has no viability payoff in this substrate, at any of the tested thresholds.** Its effect is confined to acceptance.

This is the sentence the registration anticipated: the numogram selects which attempts happen, with no viability payoff here. The alliance claim is therefore scoped to selection, not to production or quality.

## Limits

- Only depth-1 composition. Depth-2 recursion (Stage 2) may make yield depend on the core, which 1c cannot rule out.
- Four-seed calibration pilot, and one extension per axis. The extended strict arms were not re-calibrated after the extension.
- The interaction CIs are wide enough that a moderate true-core advantage of about 2% cannot be excluded.
