# Part 2 coupling — sensitivity conditions (amplitude 1.0): report and invalidity

Items 100 000–129 999 (paired by item with the main run), N = 30 000 per condition, R = 1 000 replicates, Orange, L = 30.

| Condition | M_obs (bits) | Interaction, observed (bits) | Two-sided p | Verdict as software reports it |
|---|---|---|---|---|
| κ = 4, amplitude 1.0 | 0.02258 | +0.00109 | 0.001 | "detected" |
| κ = 0, amplitude 1.0 (control) | 0.02347 | −0.00032 | 0.001 | "detected" |

## Verdict: the sensitivity result is not a valid detection

The gate-blind control, which has no coupling, is also "detected" (p = 0.001). An instrument that registers an interaction with the coupling removed cannot attribute an interaction to the coupling.

## Cause (verified)

- The clock is a deterministic function of (zone, elapsed step within the item): 237 (zone, time) cells, none with more than one clock value. The activation dynamics (`evolve_trait_step`) do not read the walk, so the "gate clock" is an elapsed-time index.
- Information changes the within-zone distribution of elapsed time, through the length of the walk before absorption. The learned state in the transition rule drifts with time. Conditioning on the clock therefore picks up information × time × learning, and not a gate-state coupling.
- At amplitude 0.2 the control was not detected (p = 0.98). The confound becomes visible only at amplitude 1.0, where the information effect is large enough to move time-within-zone.

## What this means for the registration

The registered primary result (κ = 1, amplitude 0.2; not detected, p = 0.20) is also a result about elapsed time, not gate state, and should be read with that label. The sensitivity pair is not interpretable as a sensitivity of the coupling.

## Required next step (operator decision)

For the clock to be a gate state, the activation dynamics must depend on the walker, for example by making each step's visited zone and the gate actually taken change activation. That is a new mechanism. It would need its own registration, its own pre-flight, and a clock check showing that the clock varies with the walk and not only with time.
