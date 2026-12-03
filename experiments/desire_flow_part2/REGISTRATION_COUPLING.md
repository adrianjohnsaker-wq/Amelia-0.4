# Part 2 — codetermination under the registered activation-to-transition coupling (OUR mechanism)

## What this is, and is not
This registration tests whether information and the gate clock codetermine transitions **under a coupling we define**. The coupling is not a repository mechanism. Every result is a property of this coupling. No claim is made that the Numogram, as implemented in the repository, produces codetermination. The repository's transition rule has no gate-state input; the coupling adds it.

## Mechanism (registered)
Base rule: repository transition scores (`Numogram.py`, `TensorBasedNumogramSystem.predict_transitions`, commit `60bc57df`), unmodified:
score_n = clamp( mask[z,n] · (T[z,n] + M[z,n] + tensor_strength(z) + bias_info[n]), min 0 ).

**Coupling (ours):** with activation `act` from `p316/evolve_trait_step`, flow `a_n = max(0, act[z] − act[n])`, then
w_n = score_n · (1 + κ · a_n),   p(n) = w_n / Σ w.

- κ = 0 reproduces the repository rule exactly (the gate-blind control).
- Learning: `update_transition_tensor` and `update_zone_magnetism`, unmodified, after each step.
- Information: one-hot `bias_info`, digit info ∈ {0, 1}, amplitude `amp` (repository native 0.2 from `P314Experiment1.PULSE_AMPLITUDE`).
- Clock (derived): bitmask of targets n with a flow out of z, from the same activation state.

## Design
- Per item: fresh `TensorBasedNumogramSystem(seed = item)`, fresh CCRU dynamic state, start uniform over the non-direct-entry set {0, 1, 4, 7, 8, 9} (AMENDMENT_1, start restriction, Orange), L = 30, truncation at entry into {3, 6} with the entry kept. Stalls are counted and reported.
- Substrate: Orange (primary). The warp variant is not part of this registration.
- N = 30 000 items per condition.
- R = 1 000 null replicates per condition.

## Conditions
- **Primary:** κ = 1.0, amp = 0.2.
- **Control (gate-blind):** κ = 0.0, amp = 0.2.
- **Sensitivity (exploratory, not in the decision rule):** κ = 4.0 and amp = 1.0, with κ = 0 at amp = 1.0 as its control.

The ε soft-gating parameter and its sweep from earlier drafts are **withdrawn**. The coupling replaces soft gating.

## Estimand and statistic
- M = I(info; next | zone, clock), plug-in, bits.
- Interaction I = M_obs − M_A − M_B + M_C, two-sided.
  - A: clock-shuffled (counterfactual).
  - B: info-shuffled (realizable). Information is exogenous: it is never passed to the activation dynamics, so it does not feed the gate clock.
  - C: both shuffled (counterfactual).
- Null: each replicate draws a reference clock by a within-zone permutation (no coupling), and recomputes the four cells relative to that reference. The null therefore centres near zero, and the cell biases appear in its quantiles.
- Decision statistic: T = mean over replicates of (M_obs − M_A − M_B + M_C), with the real clock as reference. Two-sided empirical p = P(|I_null − median| ≥ |T − median|).
- Reported with the result: null quantiles (2.5, 25, 50, 75, 97.5%), null shape (skew), and single-shuffle cell means.

## Gates (checked before the decision; a failed gate is reported and the result is not interpreted)
- Walk-level screen: fraction of items with ≥ 2 informative transitions ≥ 0.90.
- Stratum effective n: every (zone, clock) stratum has ≥ 50 items.
- I(info; clock | zone) < 0.2 bits (not near-deterministic).
- Self-transition rate ≤ 0.50.
- Stall count reported.

## Decision rule
Codetermination is detected **as a property of the registered coupling** when p_two-sided < 0.05 and T lies outside the 2.5–97.5% null interval. The sign is reported and interpreted, not used as a test. A null result is a null for this coupling at these strengths.

## Labels and limitations
1. The interaction arises from the coupling's form. A detection therefore characterises this coupling. It is not evidence about the Numogram beyond the coupling.
2. The control κ = 0 is the instrument check. It must not detect an interaction (expected: no detection).
3. Information strength is the repository's native 0.2 pulse. At this strength M is small. The sensitivity condition is reported, not tested.
4. Plug-in CMI bias is handled by the null ensemble, not by the point estimate.

## Exploratory runs already seen (before this registration; not used for decisions)
- N = 5 000, amp = 0.2: κ = 0 gives M = 0.0026, I = −0.0002, p = 0.38; κ = 1 gives M = 0.0023, I = −0.0002, p = 0.38; κ = 4 (N = 3 000) gives M = 0.0031, I = −0.0002, p = 0.67.
- N = 3 000, amp = 1.0: κ = 0 gives M = 0.0255, I = −0.0004, p = 0.33; κ = 1 gives M = 0.0254, I = +0.0001, p = 0.81.
- Seeds for these runs: items 0–4 999. The main run uses items 0–29 999 under separate generator seeds from the same index scheme; these overlap the exploratory items. This overlap is disclosed.
