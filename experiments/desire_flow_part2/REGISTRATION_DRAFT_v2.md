# Part 2 — codetermination of transitions by information and the gate clock (DRAFT v2, not sealed)

## Estimand
M = I(info; next zone | current zone, clock), plug-in. Codetermination = the 2×2 interaction, two-sided. This measures interaction (moderation), not total causal effect. A mediated effect of information acting on the next zone only through the clock would give M_obs ≈ 0 and no interaction; that is a stated limitation.

## Design (primary: option 1, transient-restricted per-item walks)
- **Item.** Fresh CCRU dynamic state; start zone uniform over the transient set; information class constant within the item; walk of at most L steps; truncated at the first entry into the absorbing set {3, 6}, with the entry transition kept.
- **Conditioning set.** Current zone ∈ transient set {0, 1, 2, 4, 5, 7, 8, 9}. Cells with current zone in {3, 6} are excluded by construction and not estimated.
- **Gating.** Soft, ε = 0.25 primary; sweep ε ∈ {0.05, 0.10, 0.25}. Closed gates keep weight ε × permeability.
- **Clock.** Open-set of the current zone's outgoing gates, from `evolve_trait_step` (a gate is open at step t iff activation flows source → target).
- **Information.** K = 2 primary. K = 10 is exploratory robustness only.
- **Stall.** Self-transition is an outcome. Stall rate is reported.
- **Parameters.** L and N to be fixed before the main run (see open items).

## Equivalence (not registered separately)
Option 3 (periodic reset to uniform every L steps) is option 1 reparameterized: one stream with resets is independent per-item walks with a uniform start. It is not a second analysis.

## Secondary substrate variant (labelled)
`warp_open_gates` (from `p316/DynamicNumogram.py`, "break Warp terminality"). Claims are about the variant, not the Orange topology. Pre-flight: the variant is irreducible (one strongly connected class over all ten zones; no closed proper class), so no truncation applies. It is reported as a separate analysis.

## Null ensemble (2×2)
- **Observed:** real info, real clock.
- **Info-shuffled (realizable):** info permuted across items. Info does not enter the clock dynamics, so this trajectory is realizable.
- **Clock-shuffled (surgical counterfactual):** within each zone, the open-set labels are permuted across all observations of that zone. This preserves the per-zone open-set-size distribution exactly and breaks clock coupling. It is not a realizable trajectory.
- **Both shuffled:** both operations. Counterfactual because the clock is shuffled.

Interaction I = M_obs − M_A − M_B + M_C, where A is clock-shuffled, B is info-shuffled, and C is both. The null distribution of I is computed from R replicates of the double shuffle. Decision: two-sided, |I_obs| above the 97.5th percentile of |I_null|. Single-shuffle contrasts (M_obs − M_A, M_obs − M_B) are reported alongside I.

## Pre-flight results (seed 8300, N = 3000, L = 30, K = 2; design-phase, not for inference)

| Substrate | ε | Absorbed | Median absorption time | I(info; clock \| zone) | M (plug-in) | Self-transition | Strata (≥50 items) |
|---|---|---|---|---|---|---|---|
| orange | 0.25 | 84.5% | 7 | 0.0137 | 0.0526 | 0.104 | 54 / 54 |
| warp_open | 0.25 | 0% | n/a | 0.0041 | 0.0498 | 0.128 | 56 / 56 |

ε sweep (orange): I(info; clock | zone) 0.0175 / 0.0138 / 0.0137; M 0.0503 / 0.0500 / 0.0526; self-transition 0.077 / 0.086 / 0.104 for ε = 0.05 / 0.10 / 0.25. M is flat across ε (warp: 0.044 / 0.048 / 0.050). The leak does not scale M as I had assumed. The sweep is reported as is.

Pre-registered pre-flight gates: (a) I(info; clock | zone) below 0.2 bits (not near-deterministic; H(info) = 1 bit); (b) self-transition rate ≤ 50%; (c) all strata with ≥ 50 items. Gates (a)–(c) pass on both substrates.

**These pre-flight results are measured on the per-item design. The earlier 30 000-step pass is withdrawn.**

## Open items (must be decided before sealing)
1. **Absorption rule conflicts with the data.** The rule "revise L downward if median absorption time < 2L" cannot be satisfied at any L ≥ 4 on the Orange topology: median absorption is 7 steps. Options: (i) a threshold on the fraction of transient segments with ≥ 2 transitions; (ii) accept short L and report. The operator must choose.
2. **Interaction calibration.** M is about 0.05 bits, with plug-in bias. The null interaction distribution is needed before any decision. R is to be fixed (suggest R = 500).
3. **Two labels in the earlier brief need correcting.** M_B (info-shuffled) is realizable because information does not enter the clock dynamics. The clock-shuffled cells are the counterfactual ones.
4. **L and N.** Proposed: L = 30, N = 10 000. Subject to item 1.
