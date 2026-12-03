# Redesign: a cyclic process in which information co-determines the cycles

Status: design document. Nothing here is registered or run. The next step after this document is a design-phase pilot, then a registration.

## 1. The core question

Does a cyclic process, in which the present gate-state is fed back into the walk (the past carried into the present), let information shape the process's cycles, and does it do so only because of that feedback?

The philosophical claim we are trying to show, in its operational form:

- **Whitehead:** each occasion prehends prior occasions. Here, the activation carried by earlier traversals is the prehended past, and it enters the present gate-state.
- **Cybernetics / circular causality:** the output (the walk) changes the state (activation) that shapes the next output. The loop is closed.
- **Cyclical systems (Numogram):** the process returns to zones it has visited. Return is the measurable signature of a cycle.
- **Deleuze (desiring production):** desire is productive flow. The flow term (desire's coupling to the score) is the productive part, and information is the connection that shapes the flow.

The claim is **codetermination**: information's effect on cycling depends on whether the feedback loop is present. Information alone and feedback alone should each have some effect, but the claim requires their effects to be non-additive. If they are additive, the loop is not doing the co-determining.

## 2. What the mechanism is (kept)

The walker mechanism from `experiments/desire_flow_part2` (`gen_walker.py`), with its learning intact:

- **Repository learning (always on):** `update_transition_tensor` and `update_zone_magnetism` after each step. This is the Numogram's process memory and is not manipulated. **No learning is frozen.**
- **Score:** repository transition score plus information bias (`amp`, native 0.2).
- **Activation:** `evolve_trait_step` (time dynamics, unmodified) plus the walker transfer along each traversed gate. The transfer is the feedback loop and is the only manipulated mechanism factor.
- **Clock:** the set of outgoing gates with flow out of the current zone, read from activation.

Two loops exist in this process. The learned tensors are a loop that is always on. The activation transfer is the loop under test.

## 3. What is kept and what is set aside

| Piece | Status | Reason |
|---|---|---|
| NDAX-1 canonical encoder and seals | Kept as infrastructure | Reproducibility. The NDAX-1 programme itself is closed. |
| Desire-flow v5, H0 (flow produces novel viable amalgamations) | Kept as a result | Supported on the sealed confirmatory run. |
| Desire-flow v5, H1 (processing adds to the flow) | Kept as a result | Supported on the sealed confirmatory run. |
| Desire-flow v5, H2 (topology) | Not resolvable | G-B failed on both pilots. Reported as such. |
| Walker mechanism with activation feedback | **Core, kept** | It is the process that closes the loop. |
| Per-transition interaction statistic I(info; next \| zone, clock) | **Set aside** | Shown biased. See `DIAGNOSIS_SENSITIVITY_CONTROL.md`. |
| Residual-clock estimands (Amendments 3 and 4) | **Closed** | Both failed their gates. |
| Amplitude-1.0 sensitivity | **Invalid** | Its control was detected, for the reason above. |
| Amplitude-0.2 primary (+2.8e-5, p = 0.001) | **Not established** | Measured with the biased statistic. Not used as evidence. |
| Freezing learning | **Rejected** | Removes the repository's process memory. It would move the design away from the process being tested. |

## 4. The design: a 2×2 factorial on the process

Factors (manipulated):

- **Feedback:** on (activation transfer, η = 0.12) versus off (η = 0). Learning is on in both.
- **Information:** present (bias amp 0.2 on digit 0 or 1) versus absent (bias 0).

Unit: one item (one walk from a fresh system seeded by the item index, as in the walker mechanism). Items are independent by construction.

Per item, the outcomes are:

- **Primary outcome, return rate:** the fraction of steps whose next zone was already visited earlier in the same walk. This is the cycle signature.
- **Secondary, gate breadth:** the number of distinct gates (zone → next pairs) used in the walk.
- **Secondary, length to absorption** (steps until entry into {3, 6}, capped at 30).

Primary contrast (codetermination), on item-level means:

  I = [mean(return | feedback on, info) − mean(return | feedback on, no info)] − [mean(return | feedback off, info) − mean(return | feedback off, no info)]

Inference: bootstrap 95% CI over items, sign-flip permutation p, as in the v5 analyser. The interaction is supported only if its CI excludes 0 in the predicted direction.

## 5. Predictions, stated before any run

- **P1 (loop exists):** feedback on changes return rate relative to feedback off, with information present or absent. A zero main effect means the loop does nothing measurable and the claim fails.
- **P2 (information acts):** information changes the walk at all. Without this, there is nothing to co-determine.
- **P3 (codetermination):** the interaction I is nonzero in the predicted direction. The predicted direction is fixed at registration. The working hypothesis is that feedback amplifies the information effect on return, because the loop carries information's effect forward.
- **Falsifiers:** P1 zero (no loop effect); P2 zero (no information effect); I zero (additive, so the loop does not co-determine).

Each is an acceptable result. A null on I is reported as a null on codetermination, not hidden.

## 6. What the design cannot show

- It cannot show that desire is positive or productive in a metaphysical sense. It shows a computational process with feedback that co-determines its cycles. The philosophical reading is an interpretation of that process.
- Learning is a loop that is always on, so this design does not separate learned memory from the feedback loop under test. The factorial isolates activation feedback only. That is disclosed here, not hidden.
- Outcome choices (return rate as primary) are a reading of "cycle". They are fixed before any run, and a different reading would need its own registration.

## 7. Required before registration

1. **Design-phase pilot (labelled, not registered):** check that each factor is non-inert (P1 and P2 directions), that items absorb (stall and absorption fractions reported), and that the outcome varies across items. No estimate of I is taken from the pilot.
2. **Seed block:** a new block disjoint from every consumed range in `SEED_ALLOCATION_NOTE.md`. To be confirmed against the note before registration.
3. **Size:** set from the pilot's item-level SD of the interaction contrast, as in the topology pilot.
4. **Disclosure:** the Amendment 3 and 4 results, the amplitude-1.0 invalidity, and the set-aside primary are stated in the registration, not left implicit.

## 8. Decisions needed from the operator

1. Confirm that the primary outcome is return rate (cycle signature), with gate breadth and absorption length secondary.
2. Confirm that the manipulated factor is activation feedback only, with learning on in every arm.
3. Confirm the information level: amp 0.2 only, the native value. No amplitude sweep.
4. Confirm that a design-phase pilot runs before registration.
