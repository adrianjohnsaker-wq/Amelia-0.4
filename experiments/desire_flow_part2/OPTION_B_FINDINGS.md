# Option B — repository-native codetermination (design phase; not sealed; not for inference)

Generator: `gen_repo.py` (transition = `TensorBasedNumogramSystem.predict_transitions` from `Numogram.py`, `60bc57df`, unmodified; information = one-hot `zone_bias`, K = 2 digits; learning = repository's `update_transition_tensor` and `update_zone_magnetism`, unmodified).

Smoke test: N = 1000 items, L = 30, start over {0,1,4,7,8,9}.

| Candidate clock | Result | Condition failed |
|---|---|---|
| Learned-state clock: sign of Σ magnetism over the zone's topology edges | 84–100% clock = 1 in every zone; I(info; clock \| zone) = 0.00015 bits | Collinear with zone (condition 2) |
| Elapsed steps within item (bins of 3) | I(info; time-bin \| zone) = 0.016 bits; M with time 0.029 vs 0.023 without | Confounded: information changes walk length through absorption |
| Interaction (learned-state clock) | +0.0005 bits, p = 0.67 | Not detected; clock degenerate |

## Why the repository has no usable clock

- `update_zone_magnetism` only adds the learning rate. Magnetism never decreases, so the sign of each zone's sum settles at +1 within a few visits. The learned state is a monotone counter, not an oscillating clock.
- The only oscillating time-varying state is the activation dynamics in `p316` (`evolve_trait_step`). It moves activation through gates, but the repository's transition rule does not read it.

## What option B would require

A transition rule that reads the `p316` gate activations. That coupling does not exist in the repository, so building it would make the clock our construction again, the same objection as before. Option B, as stated, cannot be executed on repository mechanisms alone.

## Operator decision

1. **Option A** (validation of the specified gating rule; no Numogram codetermination claim; gate-blind control as instrument check).
2. **Build the activation-to-transition coupling**, register it explicitly as our mechanism, and label any result as a property of that coupling.
3. **Stop the codetermination line** and report that the repository's dynamics do not support the estimand.
