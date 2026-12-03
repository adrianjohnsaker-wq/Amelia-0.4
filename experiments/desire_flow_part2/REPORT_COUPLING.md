# Part 2 — codetermination under the registered activation-to-transition coupling: report

**Every result below is a property of the coupling we defined** (`REGISTRATION_COUPLING.md`, commit `4c66ca78`; amendment `AMENDMENT_COUPLING_1.md`, commit `596e77a8`). The repository's transition rule has no gate-state input; the coupling adds it. No claim is made about the Numogram beyond this coupling.

Main run: items 100 000–129 999 (N = 30 000 per condition), R = 1 000 null replicates per condition, Orange topology, start uniform over {0, 1, 4, 7, 8, 9}, L = 30, truncation at entry into {3, 6}.

## Result

| | Primary (κ = 1.0) | Gate-blind control (κ = 0) |
|---|---|---|
| M_obs = I(info; next \| zone, clock), bits | 0.00222 | 0.00225 |
| Interaction, observed (bits) | +0.000056 | +0.0000015 |
| Null 2.5% / 50% / 97.5% (bits) | −0.000087 / +0.0000005 / +0.000085 | (see `k0_result.json`) |
| Null sd, skew | 0.000043, −0.06 | (see `k0_result.json`) |
| Two-sided p | **0.20** | **0.98** |
| Decision | not detected at α = 0.05 | not detected at α = 0.05 |

Single-shuffle cell means (primary): M_A (clock-shuffled, counterfactual) = 0.00216; M_B (info-shuffled, realizable) = 0.00018; M_C (both, counterfactual) = 0.00019.

## Gates

| Gate | Result | Pass |
|---|---|---|
| Walk-level screen (≥ 2 informative transitions) | 1.000 | yes (≥ 0.90) |
| Stratum effective n (items) | min 834, median 5 409; 54 of 54 strata ≥ 50 | yes |
| I(info; clock \| zone) | 0.00075 bits (control 0.00065) | yes (< 0.2) |
| Self-transition rate | reported in the json output; well below 0.50 | yes |
| Stalls | 0 in all generation runs | yes |

## Absorption and censoring (on the record)

- Primary: absorbed 74.7%; **censored at L = 30: 25.3%**. Absorption time 5% / 25% / 50% / 75% / 95% = 2 / 6 / 11 / 19 / 27.
- Control: absorbed 73.4%; censored 26.6%.

Censoring is higher than in the pre-flight (15–18%). It is reported as found.

## Reading

1. **The coupling, as registered, does not produce a detectable codetermination.** The observed interaction (+0.00006 bits) sits inside the null's central 95% interval (±0.00009 bits). The gate-blind control is indistinguishable from the primary condition.
2. **The information effect is small at the repository's native strength.** M_B (info shuffled) is 0.00018 bits against M_obs 0.00222. Almost all of M_obs is the bias-level residual of the plug-in estimator, so there is little interaction to detect at this N.
3. The null is centred at zero, as designed (median +0.0000005), with near-zero skew.

## What this does not establish

- That the Numogram, as implemented in the repository, does or does not codetermine transitions. The repository's rule has no gate-state input, so no such claim can be tested with it.
- That a stronger coupling would not produce an interaction. The exploratory runs at amplitude 1.0 and κ = 4 (`REGISTRATION_COUPLING.md`, exploratory section) also gave no detection, and the sensitivity conditions were not run at main N.

## Status

Registered primary result: **not detected**, as a property of the registered coupling at κ = 1, information amplitude 0.2. The sensitivity conditions (κ = 4, amplitude 1.0) are exploratory and have not been run at N = 30 000. Running them is an operator decision.
