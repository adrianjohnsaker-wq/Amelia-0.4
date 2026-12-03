# Design-phase pilot: 2×2 feedback × information (REDESIGN.md §4, §7.1)

Labelled design-phase pilot. Not a registered test. No estimate of the interaction (codetermination) contrast is taken or reported.

## Setup

- Cells: feedback on (η = 0.12) / off (η = 0) × information present (bias 0.2) / absent (bias 0). κ = 1.0 in every cell. κ = 0 would make activation inert on the walk, so κ = 1.0 is needed for the feedback factor to act at all. This is a choice made for the pilot and must be stated in the registration.
- Seeds 900000–900999, the same for every cell (paired by item). Outside every recorded range in `experiments/ndax1/preflight/SEED_ALLOCATION_NOTE.md` and the p3xx registrations, which use the 3.18M and 3.28M blocks.
- Learning on in every cell. Stalls: 0 in all four cells. Items absorbed: 74.5–74.7% in every cell.

## Non-inertness checks (P1, P2)

Mean item-level difference, paired by seed, bootstrap 95% CI:

| Check | Estimate | 95% CI |
|---|---|---|
| P1 feedback \| info | −0.0007 | [−0.0019, +0.0000] |
| P1 feedback \| no info | −0.0014 | [−0.0031, −0.0000] |
| P2 info \| feedback | +0.0035 | [−0.0047, +0.0119] |
| P2 info \| no feedback | +0.0029 | [−0.0049, +0.0116] |

**P1 fails.** The feedback factor has no measurable effect on return rate at η = 0.12.
**P2 is flat on return rate.** Information has no measurable effect on return rate, although it changes the walks (below).

## Mechanism magnitude (diag_pilot_output.txt)

| Comparison | Walks identical |
|---|---|
| Feedback on vs off, info on | 94.5% |
| Feedback on vs off, info off | 94.8% |
| Info on vs off, feedback on | 62.7% |
| Info on vs off, feedback off | 62.9% |

Feedback at η = 0.12 changes only about 5% of walks. Information changes about 37% of walks, so the information factor is active on the walk, but the primary outcome (return rate) does not register it.

## Diagnosis

1. **Magnitude.** The walker transfer moves activation by 0.5·η·(difference between connected zones). At η = 0.12 that is too small to alter most walks. The feedback factor is nearly inert.
2. **Outcome.** Return rate may be too coarse a measure to pick up a change in which gates are used. A walk that changes one gate choice often still returns at about the same rate. This was not checked directly, and it is not established here.

Neither is a finding about the philosophical claim. Both are reasons the current design cannot test it.

## What the pilot does not decide

- It does not say the feedback loop is absent from the theory. It says that at η = 0.12 this implementation barely uses it.
- The fix is not to pick a stronger η because it passes P1. That would be tuning. The strength of the feedback factor has to be set by a stated mechanism criterion before the next pilot, and recorded as a registered level.

## Options for the operator

1. **Feedback strength (mechanism criterion).** Set η so that feedback changes a stated fraction of walks, for example a level chosen from the activation dynamics of the Numogram's gate scale. Then pilot again on fresh seeds.
2. **Outcome.** Add a gate-level outcome (distribution over gates used, or the cycle-length distribution) beside return rate, and fix the primary before the next pilot.
3. **Both.** Set the factor level and widen the outcome in one revised design, then pilot once.

No further runs until one of these is chosen.
