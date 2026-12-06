AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# AQ–Numogram / DigitWorld r7 development calibration

**Status:** pre-run development registration; not confirmatory and not a full AIM test.  
**Branch:** aq-numogram-collapse-r7-20261206  
**Source:** repository DigitWorld r7 engine and P3.16 DynamicNumogramProcess, each pinned by the commit and source SHA-256 values recorded in the run manifest.

## Question

Does a live closed-loop controller that maps a DigitWorld source state through the English digit word, Land-style AQ, and Amelia’s dynamic full Numogram process produce different source-native responses and recovery trajectories from random-letter, direct-state, rewired-graph, yoked, shuffled, sham, and no-shock controls?

This run is a development calibration for the AQ-to-Numogram adapter, source actuator, resource-collapse dose, and raw-ledger path. It does not test the full AIM. It does not test a physical source or retrocausality.

## Frozen code path

1. Start each fresh DigitWorld r7 session from a unique seed in 62301–62324. Run baseline to time 20.
2. Extract native per-zone living-agent counts. Choose the lowest-index zone attaining the maximum count.
3. Map that zone index to its English digit word ZERO–NINE. Compute additive AQ with digits 0–9 and A=10…Z=35. Apply digital reduction; record raw token, sum, and root.
4. Feed the encoded zone to the repository P3.16 DynamicNumogramProcess. The process uses the full 29-gate Numogram, retained process memory, Governor, and dynamic gate weights. Record the selected gate and destination.
5. The selected destination z triggers a source-side material intervention: transfer up to 0.5 resource units from its syzygy partner 9−z to z. If the donor or target cannot support the full transfer, record the delivered amount. Source output after four native time units supplies the next feedback observation.
6. A localized collapse candidate depletes the baseline dominant zone’s resource stock by 1.0 unit before recovery. The dose sweep separately examines 0, 0.5, 1, 2, and 4 units and records population-composition displacement and survival.
7. Run four recovery opportunities, then an eight-time-unit no-input washout.

## Arms

- **canonical:** canonical AQ values and the full dynamic Numogram; feedback-selected transfers.
- **random_aq:** same token stream and graph with one seeded random permutation of A–Z values per seed.
- **direct:** feed the raw source zone directly, bypassing AQ.
- **rewired:** canonical AQ plus a seeded degree- and gate-weight-preserving graph rewire.
- **yoked:** receive a different seed block’s canonical target schedule.
- **shuffled:** receive a one-step rotation of the same seed block’s canonical target schedule.
- **sham:** receive the same shock and observation schedule, but no resource transfer.
- **no_shock:** canonical feedback and transfers without the resource depletion pulse.

All arms branch from the same newly generated seed-specific baseline checkpoint. Branches are matched counterfactuals within a seed block; they are not counted as independent replications.

## Measures

- Baseline and post-shock occupancy distribution across the ten native zones.
- Total-variation distance from the baseline occupancy after shock and after recovery.
- Top-1 forecast hit: whether the source’s post-action dominant zone equals the Numogram-proposed target.
- Resource-transfer dose, total living population, infections, vector infections, births, fissions, reconstitutions, deaths, and meltdowns.
- Per-session raw source events, baseline checkpoints, final states, and SHA-256 manifest.

Seed block is the unit of inference. Development outputs will be summarized with descriptive means and block-bootstrap intervals. They will not be used as confirmatory estimates or to declare AQ/Numogram specificity. The same sessions cannot be used to choose a parameter and claim that parameter’s efficacy.

## Freeze and stop rules

Before confirmation, review the dose-response, actuator feasibility, gate-rewire invariants, baseline pattern drift, and raw-ledger completeness. Select a collapse dose and smallest effect of interest using development results only, then write and seal a new registration and run fresh seeds. If the resource-transfer actuator rarely delivers the registered amount, if the dose fails to shift source occupancy beyond natural drift, or if source restoration is not deterministic from the baseline checkpoint, revise the component design and use new development seeds.

The current run does not test the Tree of Life graph, three independent source families, full P/M/R classification, physical-world malleability, or the full AIM. No metaphysical claim follows from its outcome.
