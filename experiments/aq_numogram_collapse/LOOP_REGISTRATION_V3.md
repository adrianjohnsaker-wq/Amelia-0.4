AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# AQ–Numogram closed-loop DigitWorld assay: development registration v3

**Status:** development calibration only; not confirmatory and not a full AIM test.  
**Branch:** `aq-numogram-collapse-r7-20261206`  
**Fresh seeds:** 62501–62524.  
**Source:** Cybergothic DigitWorld r7, with the logged material-stress adapter calibrated in the preceding v2 run.

## Question

After collapse-like resource stress, does the live chain from source-state observation through Alphanumeric Qabbala and Amelia’s P3.16 dynamic Numogram to a material source intervention produce different recovery trajectories from random-letter, word-only, direct-state, rewired, yoked, shuffled, sham, and no-stress controls? Do source observations and infection-event counts change in response to those interventions?

This is an engineered virtual-world assay. It evaluates whether the coding and feedback path is operational and whether the Numogram-controlled intervention has a measurable consequence inside DigitWorld. It does not test whether external physical reality is digital.

## Frozen source and intervention

For each fresh seed, generate DigitWorld r7 to time 20. Define (z) as the lowest-index zone attaining maximum living-agent occupancy and use the syzygy pair ({z,9-z}).

Apply the calibrated eight-time-unit stress: before every native action by an agent in either pair zone, set both pair resource pools to zero and record the extracted amount. Release the clamp, record the source response, and branch every recovery arm from that same post-stress checkpoint. The no-stress control receives an equal eight-time-unit natural interval.

Use two non-actuating context observations (baseline and post-interval) to initialize the Numogram’s retained process memory before recovery. Then perform four feedback rounds. Each round follows:

1. Observe the current dominant zone and population.
2. Build an alphanumeric source token from the English zone word, base36 living population, base36 pair population, and infection/vector-infection events since the previous observation.
3. Sum character values using digits 0–9 and A=10 through Z=35; reduce by digital root, preserving literal zero.
4. Feed the resulting zone into the dynamic Numogram, record the selected gate and proposed target.
5. Transfer up to 0.5 resource units from syzygy partner (9-t) to target (t), unless the arm is sham.
6. Advance DigitWorld for four time units and record its next state and event ledger.

After the four feedback rounds, advance an eight-time-unit washout.

## Arms

- **state_aq:** full state token, canonical AQ values, 29-gate P3.16 Numogram.
- **word_aq:** only the English dominant-zone word passes through AQ.
- **random_aq:** full state token with one seeded random permutation of A–Z values per seed.
- **direct:** pass the native dominant-zone index directly to the Numogram.
- **rewired:** canonical state token and degree-preserving gate rewire.
- **yoked:** apply the state_aq target schedule from another seed block.
- **shuffled:** apply a one-step rotation of the same seed’s state_aq target schedule.
- **sham:** receive collapse stress and source feedback, but no resource transfer.
- **no_stress:** use the canonical full-state AQ/Numogram loop after the matched natural interval.

All stress-recovery arms begin from the same seed-specific post-stress checkpoint. The seed block is the unit of inference; repeated controller steps are nested within seed.

## Measures and interpretation limits

The primary development outcomes are final affected-pair population after recovery and washout, final living population, pair share, and contrasts of state_aq with the yoked, shuffled, random_aq, direct, rewired, and sham arms. Also record token and AQ-root diversity, selected gates, proposed and applied targets, target-zone share change, prediction hit rate, resource transferred, infection/vector-infection events, births, deaths, meltdowns, and full source events.

The implementation gate requires complete raw traces for all 24 seeds × 9 arms, four feedback rounds per session, valid AQ fixtures, preserved resource totals for transfers, successful topology-control invariants, and positive clamp engagement in all stressed seeds. Any effect contrasts are development estimates only; an independent registration and fresh seeds are required for confirmation.

This operationalizes AQ arithmetic and the repository’s 29-gate Numogram. It does not assert equivalence between those 29 gates and the 32 Paths or a 5-bit system; the runtime has no registered 32-path adapter. Infection and vector-infection counts are simulator events, not biological virulence. No result can establish external agency, retrocausality, physical-world malleability, or the full behavioural AIM.