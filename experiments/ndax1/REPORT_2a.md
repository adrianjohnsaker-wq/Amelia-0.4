# NDAX-1 Stage 2a — Report: depth-2-capped composition

Governing documents: `REGISTRATION_2a.md` (sealed), `AMENDMENT_2a_anchor.md` (sealed, `SEALED_AMENDMENT_2a_SHA.txt`). Anchor: exact reproduction, `anchor_exact.py` (360/360 fields, seeds 3000–3004). Pilot: seeds 4000–4019 (`stage2a/pilot_4000-4019.jsonl`). Extension: seeds 5000–5079 (`stage2a/extension_5000-5079.jsonl`).

## Result

Depth-2-capped composition, moderate viability, active α = 2, 80 seeds (5000–5079), extension only.

| Quantity | Value |
|---|---|
| Yield, true core (depth 2) | 0.02658 |
| Yield, shuffled core (depth 2) | 0.02556 |
| Ratio, true / shuffled | 1.040 |
| **E = ratio − 1** | **+4.0%** |
| **95% seed-bootstrap CI for E** | **[+2.8%, +5.3%]** |
| Per-seed log-ratio SD | 0.057 |

**Verdict under the amended rule: inconclusive.** The CI lies entirely above zero but straddles the 5% boundary, so it fits neither "scoped out" (CI within ±5%) nor "effect present" (lower bound ≥ 10%). No confirmatory depth-2 registration is sealed.

## What this does and does not say

- **Not** "yield-locked." The pilot's point estimate (+3.5%) suggested that band. The extension moved the estimate to +4.0% with a CI that excludes zero. A small positive true-core advantage at depth-2 cap is detectable.
- **Is** small. The estimate is 3–5%, not the ≥10% that would justify a confirmatory run.
- **Is not** resolved as below 5%. The CI's upper bound (5.3%) is just above the boundary, so the data cannot say the effect is below 5%.

The rule was pre-registered and is applied as written. This is not re-read as a rescue of either the scoping claim or the alliance.

## Depth-label correction, carried forward

Stages 1b–1c were **uncapped** in composition depth (realised depth to 241). The depth-2 results here are for a **capped, much shallower** substrate. The 73% yield drop (0.108 → 0.028) is the cap binding. The 4% core advantage is a statement about capped-shallow composition only.

## Scoping statement (precision as measured)

Per-connection yield is flat across cores at uncapped composition (Stage 1c, depth to 241; true/shuffled 0.997, CI 0.987–1.007 at moderate viability). At depth-2-capped composition, the true core yields **+4.0% (95% CI +2.8% to +5.3%)** more viable amalgamations per accepted connection than the shuffled core. This is a small positive effect at the precision the 80-seed extension supports. It is not a generative advantage and does not rescue the strong quality claim. The effect is small in absolute terms; whether a 4% per-connection difference matters for the original design is a judgement this report does not make.

Together with Stage 1b (the true core lowers acceptance, H2-reverse), the numogram's effect is still predominantly at the selection layer. At depth 2 it adds a small positive quality contribution on top, not a generative one.

## Not done

- No further seeds, cells or pilots were run to narrow the interval (not chased, per the rule).
- The pilot and extension were not pooled for the decision. Pooled over 4000–4019 and 5000–5079 the estimate is +3.9% (computed); that pooling was not part of the registration and is not used.

## Next

Stage 2b (ecology) proceeds, calibrated against the acceptance-rate difference from 1b (~64% vs ~30%), per the sequencing. The hypothesis is whether the acceptance constraint pays off under volatility, independent of per-connection yield. It does not depend on this verdict.
