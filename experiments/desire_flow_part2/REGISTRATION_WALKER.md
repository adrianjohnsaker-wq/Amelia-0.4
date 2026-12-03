# Part 2 — walker-driven activation mechanism (OUR mechanism; registered before its main run)

## What this is
A mechanism we define. Every result is a property of this mechanism. No claim is made about the Numogram as implemented in the repository. The repository's dynamics do not read the walk; this mechanism adds the walk → activation path.

## Mechanism (registered)
1. **Base rule (repository, unmodified):** transition scores from `Numogram.py` (`TensorBasedNumogramSystem.predict_transitions`, `60bc57df`), with the learning updates `update_transition_tensor` and `update_zone_magnetism` after each step.
2. **Activation dynamics (repository, unmodified):** `evolve_trait_step` from `p316/DynamicNumogram.py`, applied each step, with zone state from `deep_zones` and gates from `deep_gates`.
3. **Coupling to the transition (ours):** with `act` the activation after step 2, flow `a_n = max(0, act[z] − act[n])` and `w_n = score_n · (1 + κ · a_n)`, `p(n) = w_n / Σ w`.
4. **Walker-driven activation (ours):** after the walk takes gate z → n, `amount = η · max(0, act[z] − act[n])`, then `act[z] −= 0.5·amount` and `act[n] += 0.5·amount`, clipped to [0.04, 0.98]. The 0.5 split and the clip follow `evolve_trait_step`'s gate transfer. η is registered as **η = 5.0**.
5. **Clock (derived):** bitmask of outgoing targets n with `act[z] > act[n]`, from the walker-driven activation.
6. **Information:** one-hot `zone_bias` pulse on digit ∈ {0, 1} (`P314Experiment1._zone_bias`). Information enters only the transition scores, so it is exogenous to the dynamics.

## Why η = 5.0 (pre-registered basis)
A scan of η on 1 000 items, measuring the share of (zone, time) cells that take more than one clock value (a clock that varies only with time has 0%, since the dynamics are otherwise deterministic):

| η | Share of (zone, time) cells with >1 clock value |
|---|---|
| 0.12 | 0.8% |
| 0.5 | 5.5% |
| 2.0 | 19.8% |
| 5.0 | 49.8% |
| 10.0 | 51.1% |

η = 5.0 is the smallest tested value at which at least half of the cells are walk-dependent. Results are reported with that share as the walk-dependence statistic.

## Conditions
- **Primary:** κ = 1.0, amplitude 0.2 (repository native), η = 5.0.
- **Control (gate-blind):** κ = 0.0, amplitude 0.2, η = 5.0. Transitions do not use the clock; the walker-driven activation is still present. **If the control registers an interaction, the primary result is invalid.**
- **Sensitivity (gate-conditional):** amplitude 1.0 with κ = 1 and κ = 0. Reported only if the stratum gate passes. Pre-flight indicates it will not pass at N = 30 000 (see below).

## Design
- Per item: fresh `TensorBasedNumogramSystem(seed = item)`, fresh CCRU state, start uniform over {0, 1, 4, 7, 8, 9}, L = 30, absorption at {3, 6} with the entry kept.
- Items: **indices 200 000–229 999** (N = 30 000). Fresh; not used before this registration. Items paired by index across conditions.
- R = 1 000 null replicates per condition.

## Stratum pooling (registered)
Strata (zone, clock) with fewer than 50 items are pooled into a single rare code per zone, applied to the observed data before any shuffle. The stratum gate is then applied to the pooled strata.

## Estimand, null and decision (as registered for the coupling)
- M = I(info; next | zone, clock), plug-in, bits.
- Interaction I = M_obs − M_A − M_B + M_C. A: clock-shuffled (counterfactual). B: info-shuffled (realizable; information is exogenous to the dynamics). C: both (counterfactual).
- Null: each replicate draws a reference clock by a within-zone permutation and recomputes the four cells relative to it. Centred near zero by construction; the cell biases appear in its quantiles.
- Decision: codetermination is detected **as a property of the walker-driven coupling** when p_two-sided < 0.05 and T lies outside the 2.5–97.5% null interval. A detection in the control, or a failed gate, makes the result invalid.

## Gates (checked before the decision)
1. Walk-level screen (≥ 2 informative transitions) ≥ 0.90.
2. **Walk-dependence:** at least 25% of (zone, time) cells take more than one clock value. This is what distinguishes the new clock from the time-only clock that was invalid.
3. Stratum gate: every pooled (zone, clock) stratum has ≥ 50 items.
4. I(info; clock | zone) < 0.2 bits.
5. Self-transition rate ≤ 0.50.
6. Stalls reported.

## Pre-flight (exploratory, N = 5 000, R = 30; not used for decisions)
| Condition | I(info; clock \| zone) | M_obs | Interaction | p | Stratum n min (pre / post-pooling) |
|---|---|---|---|---|---|
| κ = 1, amp 0.2 | 0.0010 | 0.0029 | +0.00002 | 0.97 | 10 / to be checked at N = 30 000 |
| κ = 0, amp 1.0 | 0.0081 | 0.0245 | −0.00038 | 0.10 | 2 / 1 (fails) |
| κ = 1, amp 1.0 | 0.0084 | 0.0245 | +0.00004 | 0.87 | 1 / 1 (fails) |

The amplitude 1.0 stratum (zone 1, clock with target 7 open) has one or two items at N = 5 000. It will have about six items at N = 30 000, which fails the gate. The sensitivity condition is therefore reported as not estimable at this N, not interpreted.

## Labels and limitations
1. The result characterises the walker-driven coupling we defined. The repository's dynamics do not contain it, so this is not a Numogram claim.
2. The walk-dependence gate is a property of this mechanism at η = 5.0. Other η values are not tested in the main run.
3. Information strength is the repository's native 0.2 pulse. At this strength M is small. The plug-in bias is handled by the null.
4. The walker transfer constants (0.5 split, clip) mirror `evolve_trait_step`. Other choices would give other results.

## Relation to earlier results
The time-only clock results (`REGISTRATION_COUPLING.md`, `REPORT_COUPLING.md`, `SENSITIVITY_REPORT.md`) are superseded by this mechanism. Their sensitivity result is invalid, because the clock was an elapsed-time index. The primary result of that registration stands as a result about elapsed time, not gate state.
