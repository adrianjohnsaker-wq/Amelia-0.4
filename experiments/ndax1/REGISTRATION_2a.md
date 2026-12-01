# NDAX-1 Stage 2a — Registration (depth-yield pilot)

## Question
Does a depth cap on composition change which core yields more viable amalgamations per accepted connection? Stage 1c established that depth-1-equivalent (uncapped) composition is yield-flat across cores. Stage 2a asks whether bounding composition depth at 2 makes yield core-dependent.

This is a **pilot**. Its result decides whether a confirmatory depth-2 registration is sealed. The pilot is not itself confirmatory.

## Corrections carried forward
- Stages 1b–1c are **uncapped** in composition depth, not depth 1 (see `REPORT_1c.md`, Correction). The sealed 1c registration labels this "depth 1"; that label is wrong and is corrected here.
- Therefore the anchor cells are **uncapped** (the Stage 1c substrate), not a depth-1 cap. A depth-1 cap (primitive-only parents) cannot reproduce 1b and is not run.

## Composition rule (sealed before the pilot)
- **Ordered-parent composition, unchanged from 1b/1c:** for parents L < R by entry ID, `feat_d = frac(Σ_k W_L[d][k]·f_L[k] + W_R[d][k]·f_R[k])`. `W_L`, `W_R` are per-world 4×4 matrices from stream `seed·1000+41`. Composites have stable entry IDs and join the pool in creation order.
- **Depth:** `depth(primitive) = 0`; `depth(composite) = 1 + max(depth(L), depth(R))`.
- **Depth cap (the only active cap):** `depth_cap = 2` for depth-2 cells, `None` (uncapped) for anchor cells. If `1 + max(depth(L), depth(R)) > cap`, the connection is **accepted** (energy spent, routing advanced, reuse counted) but **no composite is created**. Refused attempts are logged. Accepting refused attempts keeps acceptance identical across caps, so acceptance is a comparable baseline. The refusal rule is therefore part of the treatment, not of the controller.
- **Component-count cap:** none. Member sets are bounded at 12 primitives by construction, so a cap would be inert. Not applied.
- **Total-size cap:** none (inert, as above). Not applied.
- **Tree logging:** full composition trees are not written (≈12 000 composites per run). The registered logs are per-depth counts of created, viable, novel and interesting-amalgamation composites, plus refused counts, max depth and mean depth. This deviates from the review's "log full trees" request and is declared here.
- Viability, acceptance, controller, novelty window, eviction hazard, `R_HIT = 0.07`, targets and persistence/reuse thresholds are all unchanged from 1c.

## Cells
Four cells, moderate viability, active α = 2:
- {uncapped, depth-2} × {true, shuffled}.

The review requested {depth 1, depth 2}. Depth 1 is replaced by uncapped for the reasons above.

## Seeds
- **Pilot seeds 4000–4019** (20 per cell, 80 runs). Used for the anchor check, the effect estimate, and the sizing for the decision rule below.
- **Confirmatory seeds 5000–5049** are reserved and will not be used unless the decision rule below calls for a confirmatory depth-2 registration. They are never reused.

## Anchor check (must pass before any effect is read)
Both uncapped cells, pooled over pilot seeds, must have per-connection yield within the **Stage 1c moderate true-core bootstrap CI: [0.0921, 0.1062]** (seed bootstrap, 10 000 resamples, pooled yield 0.0994). If either uncapped cell falls outside, the depth-2 code path has introduced drift. **The pilot is then invalid. Stop and fix; do not read the depth-2 effect.**

## Primary measure
**Depth-2 yield ratio:** `R = (pooled viable amalgamations per accepted connection, depth-2 true) / (same, depth-2 shuffled)`. Effect `E = R − 1`. Point estimate and 95% CI by seed bootstrap (10 000 resamples). Pooled yield is `Σ ia_count / Σ accepts` over pilot seeds.

**Confirmation model (reported alongside, not used for the decision):** negative binomial, `ia_count ~ core + offset(log accepts)`, on the depth-2 cells. Overdispersion is checked. If Poisson, use Poisson.

## Decision rule (fixed before the pilot)

Using `|E|`, the absolute point estimate from the pilot:

| Observed |E| | Decision |
|---|---|
| < 5% | **Yield-locked at depth 2.** Do not proceed to a confirmatory 2a. Report the depth-2 null as the scoping result. |
| 5% to < 10% | **Inconclusive.** Do not seal a confirmatory 2a and do not chase the effect with further pilot seeds or extra cells. Report as inconclusive. |
| ≥ 10% | **Seal a confirmatory depth-2 registration.** Its size is set from the pilot's per-seed log-ratio SD for 80% power at α = 0.05, two-sided, to detect |E| = 10%. Its sign is that observed in the pilot. |

Sign: a positive E means true > shuffled. The decision uses |E|. Direction is reported, not used to choose the threshold.

## Interpretation rules
- A depth-2 effect is not a claim about the strong claim. Even a confirmed ≥10% depth-2 effect would be a claim about bounded-depth composition, and the report must say so.
- Depth distribution (per-depth yield, viable fraction per depth, refused fraction) is reported descriptively regardless of the decision.
- Nothing in this pilot is used to choose the cap value, the cells, the threshold or the seeds after it runs.

## Not in 2a
Ecology (Stage 2b), depth-3 caps, transfer (H5 remains secondary), mediation.

## Sealing
This file is committed before the pilot runs. Its SHA-256 goes to `SEALED_REGISTRATION_2a_SHA.txt`.
