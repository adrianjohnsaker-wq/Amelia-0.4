# Why the amplitude-1.0 gate-blind control is detected

Diagnosis on the N = 400 000 data (`sbig/s0` = control κ = 0, amp 1.0; `big/k0` = control κ = 0, amp 0.2). Plug-in MI in bits. Computed after Amendment 4 was recorded (`a4081fd7`). No registered estimand was changed by this note.

## Measured dependencies

| Quantity | Control, amp 1.0 | Control, amp 0.2 |
|---|---|---|
| I(info; next \| zone) (main effect) | 0.02339 | 0.00184 |
| I(info; next \| zone, clock) | 0.02297 | 0.00185 |
| I(info; clock \| zone) | 0.00756 | 0.00062 |
| I(clock; next \| zone) | 0.00066 | 0.00010 |
| I(clock; next \| zone, info) | 0.00023 | 0.00011 |

Within-zone clock shuffle (counterfactual A): M_A = 0.02341, which equals I(info; next | zone) = 0.02339. The statistic's observed value is M_obs − M_A = −0.00044, the number reported as the control's detection.

## Cause

1. The control is gate-blind in the transition rule (κ = 0 removes the flow term), but the clock is read from the activation state, and activation is driven by the same walk history that updates the learned tensors T and M. The learned tensors do enter the transition score. So the clock carries information about the next zone even with κ = 0: I(clock; next | zone, info) = 0.00023 bits at amp 1.0.
2. The statistic is I(info; next | zone, clock) − I(info; next | zone) in effect. When the clock is informative about next, conditioning on it "explains away" part of the info main effect. The within-zone shuffle removes that dependence and so recovers the main effect. The difference is therefore nonzero whenever the clock carries next-information, whether or not gates couple to the walk.
3. The main effect of info is large at amp 1.0 (0.023 bits, about 13× the amp-0.2 value), and info shifts the clock distribution (0.0076 bits). That makes the explaining-away term large enough to be detected (p = 0.001 in the registered run).

## Consequences

- The control is not a valid null for this statistic at amp 1.0. Its premise, that the clock carries no next-information without gates, is false.
- At amp 0.2 the control's term is small (0.0001 scale), so it passed, but the same premise is false there too (I(clock; next | zone, info) = 0.00011).
- The amp-0.2 primary detection (+2.8e-5) uses the same statistic. Its sign is positive while the control artefact is negative, but this is not established. The primary's validity has not been shown.

## Options (not yet registered)

- **Change the amplitude.** Not recommended. Lowering the amplitude until the control passes would be tuning to the gate.
- **Change the control and the statistic together.** Freeze the learned tensors (no `update_transition_tensor` / `update_zone_magnetism`) in both primary and control, so that with κ = 0 the next zone depends only on (zone, info) by construction. Replace the shuffle-difference with a within-(zone, info) clock permutation null, which keeps the clock–info dependence and destroys only the clock–next route. The null is then zero in expectation for the κ = 0 control. Cost: freezing learning removes the repository's learning from the walk, so the sensitivity arm tests a different mechanism from v5. This must be disclosed and registered before any run, and the premise has to be checked on a pilot first.
