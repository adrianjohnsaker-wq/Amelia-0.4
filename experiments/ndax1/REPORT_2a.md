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

## Status of the claims (as measured)

- **Uncapped composition (Stage 1c, depth to 241):** per-connection yield is flat across cores. True/shuffled ratio 0.997 (CI 0.987–1.007) at moderate viability. This is a null on the quality claim at that substrate.
- **Depth-2-capped composition (Stage 2a):** **inconclusive.** E = +4.0%, 95% CI +2.8% to +5.3%. The CI excludes zero and straddles the registered 5% boundary. No verdict beyond that is licensed. In particular, this report does not call it "yield-locked," and it does not call the strong quality claim refuted at depth 2.

The two results are different substrates and are not numerically related. They are not one bounding the other.

**Not for citation.** A pooled pilot-plus-extension estimate was computed during analysis. It pools a pilot whose anchor was amended and is not decision-grade. It does not appear in this report, abstracts or figures.

**Programme status.** The quality question is open at depth 2. The substrate will be reworked and redesigned, in a later review, to reach a conclusive verdict. This report does not treat the current state as final.

## Next

Stage 2b (ecology) proceeds, calibrated against the acceptance-rate difference from 1b (~64% vs ~30%), per the sequencing. The hypothesis is whether the acceptance constraint pays off under volatility, independent of per-connection yield. It does not depend on this verdict.
