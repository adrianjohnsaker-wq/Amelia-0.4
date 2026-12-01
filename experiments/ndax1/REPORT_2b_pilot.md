# NDAX-1 Stage 2b — Recovery pilot report (seeds 6000–6019): NOT USABLE FOR CALIBRATION

Rules: `RULES_2b_pilot.md` (committed before analysis; disclosure of the earlier single run is in that file). Analysis: `analyze_2b_pilot.py` → `stage2b/pilot_analysis_log.txt`. Data: `stage2b_pilot_6000-6019.jsonl`.

## What the rules output

| Rule | Output | Usable? |
|---|---|---|
| Recovery latency, period rule | T_r = 1000 steps; P_slow = 4000; P_fast = 1000 | **No.** T_r is the floor of the search window. See below. |
| Censored fraction | 2.5% (≤ 50%, rule valid) | Formally yes; uninformative |
| Core latency difference | true 1000 vs shuffled 1028, Mann–Whitney p = 0.42 | No |
| Usefulness survival S | 0.0005 → "saturates, extend to 25%" | **No.** The measure is degenerate. See below. |
| Harmonic check | peak/median = 1.39 < 5 → no harmonic | Yes, as a rule output. Periodic arm tests regular shifts only. |
| Post-shift accepts, 2 000 steps (median) | true 1 279, shuffled 1 416 | Yes, as descriptive logging. |

## Why the recovery and magnitude outputs are degenerate

- **Pre-shift hit rate is ~0.0003–0.0006 per step**, about 0.7–1.2 hits in the 2 000-step baseline window. A recovery threshold of 0.8 × baseline is therefore reached almost immediately, and the earliest possible check is 1 000 steps after the shift. The latency is measuring the search floor, not recovery.
- **Usefulness survival S = 0.0005.** At R_HIT = 0.07, almost no viable composite lies within the hit radius of any target, before or after a shift. The "useful" fraction is near zero regardless of shift size, so the magnitude rule cannot distinguish 50% from any other magnitude. Its verdict ("saturates") is an artefact of the measure.

Both outputs follow from the registered rules applied to a substrate with too few hit events to support them. They are not evidence about shift magnitude or recovery timescale.

## Consequence

- **2b is not sealed.** Period and magnitude cannot be set from these values. Sealing on them would be the failure mode the sequencing was meant to prevent.
- The harmonic result (no harmonic, peak/median 1.39) is a substrate property and stands as a descriptive finding: the true core's syzygy routing shows no periodicity at the 20–5 000-step scale.
- The acceptance difference after a shift (≈ 12% fewer post-shift accepts for true) is descriptive and consistent with 1b's acceptance gap.

## Decision needed

A usable recovery pilot needs a substrate with a workable hit rate. Options, each requiring a new pre-registered pilot under new rules:

1. **Raise the hit signal**: a larger R_HIT or a graded reward (e.g. distance-weighted utility) so the baseline has enough events for a recovery window. This changes the substrate's reward and needs its own calibration.
2. **Use a recovery measure not based on hits**: e.g. the rolling acceptance rate or the viable-amalgamation rate, which is well populated. This tests recovery of production rather than of task success, and is a different hypothesis from the one 2b specifies.
3. **Stop 2b here** and report that ecology calibration was not possible at the current hit rate.

My recommendation is option 1, with the R_HIT rule from 1b re-run on the uncapped substrate, since that keeps the reward task the 2b hypothesis is about.
