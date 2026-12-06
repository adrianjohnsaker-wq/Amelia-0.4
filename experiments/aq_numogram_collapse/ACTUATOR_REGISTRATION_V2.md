AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# AQ material actuator v2: development registration

**Status:** pre-run development calibration. Not confirmatory and not a full AIM test.  
**Branch:** `aq-numogram-collapse-r7-20261206`  
**Seeds:** 62401–62424, newly generated and not used in the first calibration.  
**Source:** Cybergothic DigitWorld r7 with a logged stress adapter. The source engine and implementation hashes will be included in the workflow manifest.

## Reason for this follow-up

In the first r7 calibration, one-time depletion doses of 0, 0.5, 1, 2, and 4 resource units produced the same four-time-unit occupancy displacement in every seed block. The 1-unit shock and no-shock arms also had identical post-shock occupancy. This failed the registered actuator gate. The source’s baseline dominant zone was zone 3 in all 24 seed blocks; the canonical input was therefore the single token `THREE` on 90 of 96 feedback turns. This follow-up calibrates a stronger source-side material actuator before reopening AQ/Numogram efficacy.

## Question

Does repeatedly emptying the finite resource stocks in a source’s baseline-dominant Numogram zone and its syzygy partner, before native actions in either zone, produce a dose-duration response in pair occupancy or survival beyond time-matched natural drift? After release, do population and infection-event measures recover, continue to deteriorate, or remain unchanged?

## Conditions

For every fresh seed, branch all conditions from the same time-20 baseline checkpoint. Let `z` be the lowest-index zone attaining maximum living-agent occupancy and let the affected pair be `{z, 9−z}`.

- `natural_2`, `natural_4`, `natural_8`: no intervention; time-matched controls.
- `pulse_2`: set both pair resource stocks to zero once at time 20, then allow native dynamics for two time units.
- `clamp_2`, `clamp_4`, `clamp_8`: during the stated interval, immediately before every native action by an agent in either pair zone, set both pair resource stocks to zero and record the removed amount and event.

After each interval, release the clamp and advance all conditions for eight time units. The clamp is a deliberately engineered perturbation to the virtual source’s material boundary; it is not spontaneous collapse.

## Measures and analysis

Record baseline, post-stress, and post-release zone occupancy, pair population/share, total living population, resource stocks, clamp counts and removed stock, infection/vector-infection events, deaths, meltdowns, births, reconstitutions, full source event ledgers, and end states.

The primary actuator gate is a paired-by-seed decrease in affected-pair population after stress versus its time-matched natural control. The actuator gate passes only if at least one sustained clamp duration has a negative 95% block-bootstrap interval for that contrast and every seed in that condition has a positive clamp count. Report the other measures as descriptive development outcomes. Seed block is the unit of inference; time points are not independent replications.

If the clamp fails this gate, do not proceed to AQ/Numogram efficacy claims: redesign the source actuator or choose a source with a directly manipulable resource boundary and use new seeds.

## Scope

This calibration uses one engineered virtual ecology. Infection counters are source-simulator events, not biological virulence. The result cannot establish physical-world malleability, external agency, retrocausality, a Tree of Life mapping, or the full behavioural AIM.