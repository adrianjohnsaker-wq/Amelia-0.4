# Specification v7: routed output feeds back into intensity

Status: specification for Register 19. Sealed with `REGISTER_19_FEEDBACK.md`. The output rule is unchanged from v6 (`SPEC_v6_ROUTING.md`). This spec adds one term to the intensity update.

## 1. What changes

v6 (`flow16.py`): intensity I changes by decay and by the event increment only.

    I ← I(1 − λ)  every step
    I ← I + γ     on each event                       (γ = 0.5)

v7 (`flow19.py`): each event also adds the number of gate traversals in its routed output.

    I ← I + γ + ζ · G_event                           (on each event)

where:
- `G_event` is the number of gate traversals made by that event's routes, summed over the K − 1 = 3 route segments. A gate traversal is a step along a canonical (or shuffled) gate in `route()`.
- Non-gated jumps add nothing: a jump segment has `gates = []`, so it contributes 0 to `G_event`. This follows from the v6 rule that jumps add nothing to W_p.
- With `proc = none` (no routing), `G_event = 0`.
- ζ ≥ 0 is a scalar. ζ = 0 gives v6 exactly.

Everything else is unchanged: desire walk, endorsement, W_p recording (κ = 1.0 per gate traversal), viability, novelty, and all parameters (b₀ = −1.0, b₁ = 0.1, λ = 0.02, γ = 0.5, ε = 0.05, K = 4, T = 20 000).

## 2. Why this term

Desire increases through interaction with the Numogram: each event's output passes through gates and zones, and the traversals it makes are the interaction. The v6 model holds desire production fixed (events are identical across arms, because the event rule depends on I, and I did not depend on routing). Feedback of routed output into I is the minimum change that lets the Numogram structure affect how much desire is produced. It is the user's decision (routed output feeds back into intensity). The choice of traversal count as the feedback quantity, and its scale, are the author's specification and are stated here so they can be checked.

## 3. Choice of ζ

ζ is chosen before the registered run on the consumed seed 8100 by a range check on the event rate alone, not on any outcome. The pilot (events per 20 000 steps, seed 8100):

| ζ | events | event rate | gate steps | jumps |
|---|---|---|---|---|
| 0 | 12 987 | 0.65 | 38 962 | 108 |
| 0.02 | 14 851 | 0.74 | 44 581 | 112 |
| 0.05 | 17 012 | 0.85 | 50 944 | 242 |
| 0.10 | 18 811 | 0.94 | 56 526 | 34 |

Rule fixed in advance: take the largest value in {0.02, 0.05, 0.10} whose event rate stays below 0.90 on the pilot seed. That is ζ = 0.05. ζ = 0.10 is near saturation (events approach the T-step ceiling), so the intensity dynamics would be dominated by the ceiling rather than by routing. The pilot used consumed seed 8100 (Register 16 canonical reproduced: events 12 987, jumps 108), so it is not part of any registered outcome.

## 4. Verification before sealing

- `flow19.run_cfg(8100, {"zeta": 0.0})` reproduces `flow16.run_cfg(8100)` exactly: events, viable, novel_viable, distinct_outputs, gate_steps, jumps and seq_digest are equal.
- With ζ = 0.05, the event count changes as in the pilot (17 012); the other fields change, as expected.

## 5. Limits

- One feedback scale (ζ = 0.05). No dose-response claim.
- Feedback changes event counts. Per-event rates and per-run totals therefore move in different ways. The registered primaries report both.
- Feedback uses gate traversals, so it depends on route length through the Numogram. It does not test an alternative feedback (for example, on zones visited or on the record).
- One substrate: the v5 parameters and the v6 routing rule, with the v7 intensity term.
- No readback test.
