# Walker-driven coupling — main run at N = 400 000 (primary and control)

Registration: `REGISTRATION_WALKER.md` (sealed `0aa75d26`), amended by `AMENDMENT_WALKER_1.md` (sealed `cb854f9b`, N = 400 000, items 300 000–699 999). Results: `walker_primary_N400k_result.json`, `walker_control_N400k_result.json`. The items are not committed; they regenerate with `gen_walker.py` at κ = 1.0 / 0.0, amplitude 0.2, η = 5.0, in 10 000-item chunks.

This is a property of the walker-driven coupling we defined, not a Numogram claim.

## Gates (both conditions, N = 400 000)

| Gate | Primary (κ = 1) | Control (κ = 0) | Requirement | Result |
|---|---|---|---|---|
| Walk-level screen | 1.000 | 1.000 | ≥ 0.90 | pass |
| Strata below 50 items, before pooling | none | none | every stratum ≥ 50 | pass |
| I(info; clock \| zone) | 0.00064 bits | 0.00062 bits | < 0.2 | pass |
| Stalls | 0 | 0 | reported | — |
| Censored at L = 30 | 25.0% | 26.5% | reported | — |
| Walk-dependence (zone, time) cells | passed at N = 30 000 (51.9%) | same mechanism | ≥ 25% | pass |

All gates pass. The pooling rule was not needed at this N.

## Results (R = 1 000 null replicates)

| | Primary (κ = 1) | Control (κ = 0, gate-blind) |
|---|---|---|
| M_obs = I(info; next \| zone, clock), bits | 0.00180 | 0.00185 |
| Interaction, observed (bits) | **+0.0000282** | −0.0000028 |
| Null 2.5% / 97.5% (bits) | −0.0000069 / +0.0000068 | (see control json) |
| Two-sided p | **0.001** (the minimum at R = 1 000) | 0.40 |
| Decision | **codetermination detected, as a property of the walker-driven coupling** | not detected |

The control, which has the walker-driven activation but no transition coupling, is not detected. The earlier time-only clock was detected in its control at amplitude 1.0. So the detection in the primary is not the time confound. It comes from the coupling.

## Reading

1. The detection is real under the registered decision rule. The primary interaction lies outside the null's 95% interval, and the gate-blind control stays inside it.
2. **The magnitude is very small.** The interaction is 2.8 × 10⁻⁵ bits, about 1.5% of M_obs (0.0018 bits). The information effect on the next zone is weak at the repository's native amplitude, and the detection is possible only because N = 400 000.
3. The detection is a property of the registered coupling (κ = 1, amplitude 0.2, η = 5.0). It says nothing about the Numogram as the repository implements it, and its size should not be read as an effect of practical scale.

## Not run

The amplitude-1.0 sensitivity conditions were registered for N = 30 000, where their stratum gate failed. They have not been run at N = 400 000. Their status is unchanged.
