# Part 2 — pipeline controls (design phase; not sealed; not for inference)

Scripts: `main_v3.py` (pipeline), `additive_test.py` (diagnostic variant). Start restriction for Orange per the pending amendment; N = 2000 and R = 20 (debugging only).

| Variant | I_obs (bits) | p (two-sided) | Reading |
|---|---|---|---|
| Registered-form gating, ε = 0.25 (multiplicative open × info bias) | +0.0102 | 0.048 | Detected |
| Additive info bias (repository-style `context_bias`, bias 0.5), ε = 0.25 | +0.0230 | 0.048 | Detected, larger |
| Gate-blind transitions, ε = 1.0 (closed gates weighted the same as open) | −0.0010 | 0.19 | Not detected |

## What this shows

1. The instrument is quiet when the gate state does not enter transitions (gate-blind control). It is not a generic artefact.
2. The interaction appears whenever the gate state enters the transition weights, in both the multiplicative and the additive forms.
3. The repository's dynamics do not contain that coupling. `p316` moves activation through gates, and `Numogram.py` uses a static topology mask with additive context bias. The coupling between gate state and information selection comes from the rule defined here, not from the Numogram.

## Consequence for registration

A detection under this design is a property of the specified gating rule. It is not a finding about the Numogram's codetermination. Sealing it as a Numogram claim would be a construction-level result, the same failure as earlier Part 2 drafts. The start-restriction amendment, R = 1000 and the per-item pre-flight stand. The estimand needs an operator decision before sealing:

- (A) Register the study as a validation of the specified gating rule, with the gate-blind control as the instrument check, and make no Numogram claim.
- (B) Redesign so that information and gate state interact only through mechanisms the repository contains. That needs a transition rule the repository already has, which does not exist yet.
