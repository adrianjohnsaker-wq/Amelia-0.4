# Walker-driven coupling — sensitivity conditions (amplitude 1.0) at N = 400 000

Registration: `REGISTRATION_WALKER.md` (sealed `0aa75d26`), `AMENDMENT_WALKER_1.md` (`cb854f9b`, N = 400 000), `AMENDMENT_WALKER_2.md` (`53036637`, sensitivity conditions at N = 400 000 on items 300 000–699 999, paired with the main run). η = 5.0; Orange; L = 30; R = 1 000.

Results: `sens_primary_N400k_result.json`, `sens_control_N400k_result.json`.

## Gates (both conditions)

| Gate | Sensitivity (κ = 1, amp 1.0) | Control (κ = 0, amp 1.0) | Result |
|---|---|---|---|
| Walk screen | 1.000 | 1.000 | pass |
| Strata below 50 items, before pooling | none | none | pass |
| I(info; clock \| zone) | 0.00748 | 0.00756 | pass |
| Censored at L = 30 | 31.3% | 33.0% | reported |

All gates pass. The stratum gate that failed at N = 30 000 now passes at N = 400 000.

## Results (R = 1 000)

| | Sensitivity (κ = 1, amp 1.0) | Control (κ = 0, amp 1.0) |
|---|---|---|
| M_obs, bits | 0.02281 | 0.02296 |
| Interaction, observed (bits) | −0.00015 | **−0.00044** |
| Two-sided p | 0.001 | 0.001 |
| Decision (as software reports it) | "detected" | "detected" |

## Verdict: the sensitivity result is invalid

Under the registration, the sensitivity result is interpretable only if the gate-blind control is **not** detected. The control is detected, with an interaction of −0.00044 bits, larger in magnitude than the primary's effect at amplitude 0.2. An interaction that appears with the coupling removed is not attributable to the coupling. The sensitivity result is therefore not reported as a detection of codetermination.

## Cause

The same confound seen before at amplitude 1.0. The walker-driven clock is partly walk-dependent, but at this information strength the information still shifts the time-within-zone distribution, and the learned state in the transition rule drifts with time. Conditioning on the clock picks up that information × time × learning association, and the control shows it. At amplitude 0.2, the control is quiet (`REPORT_WALKER_N400K.md`), so the primary result is not affected. The confound grows with information strength.

## Status

The sensitivity conditions do not identify a property of the coupling at amplitude 1.0. Any further sensitivity analysis needs a clock that is independent of time-within-zone and learned state, which the current design does not provide.
