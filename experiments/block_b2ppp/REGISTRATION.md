# Block B2 triple prime registration: intervention on input uptake, and path closure

Registered 10 December 2026, before any registered seed of this test was run. Branch `block-b2ppp-20261210`, cut from the B2 double prime result commit. Runner `experiments/block_b2ppp/run.py`; it loads the B2 prime runner (forms, state features) and the Block B lineage builder unchanged. Requested by Adrian after B2 double prime.

## Background

B2 prime found order and gate-valid orderings shift the memory state; B2 double prime found input uptake (inputs the substrate follows) accounts for about a third (total strain) to a half (hysteresis tension) of that effect, by a linear within-lineage slope. Two code-level facts, read before registering, shape this test. (i) In `step`, an input changes behaviour only through a +0.35 score bonus for an open-gate target of the current zone. (ii) `ProcessFieldMemory.append` consumes only the event's target zone, flux delta and phase coherence; the stored input zone is not used in strain, hysteresis or bias. So memory state is a function of the traversed path (the sequence of source and target zones) and the prior state, and the input label acts only by selecting the path. The informative questions are therefore (a) whether the order effect survives when uptake is equated by intervention, and (b) whether the traversed path's flux and coherence profile, the quantities the memory consumes, accounts for the effect. (b) is close to an accounting identity and is registered as a closure check, not as a discovery.

## Design

New seeds: lineages 3920000 + i, probes 3925000 + i, forms 3928000, sign-flips 3929000; 192 lineages; the B2 prime form set regenerated on the new form seed (12 gate-valid walks of eight symbols, each with 2 partial and 4 scrambled orderings). Each form is run on each lineage three ways from the same pre-state, after the forced natural entry:

- **Real**: the form as input under the real dynamics (as in B2 prime).
- **Clamp (full uptake)**: at each of the eight steps the transition is forced to the input zone with the frozen forcing routine (normal inscription mode), so every input is followed whether or not a gate leads there.
- **Free (no input)**: eight steps with no input.

Features are the four B2 prime state features. Mediators, from the memory events of the passage: mean flux delta and mean phase incoherence (one minus phase coherence) over the nine events.

## Decision rule (9th confirmatory test; alpha = 0.05/9)

Machinery check: under Free the valid-minus-scrambled contrast must be exactly zero (absolute value below 1e-12) for every lineage and feature, since all forms then produce the same run. If not, the verdict is INVALID_MACHINERY.

H2, the order effect survives an intervention that equates uptake: for total strain and hysteresis tension both, the Clamp valid-minus-scrambled contrast is positive with one-sided paired sign-flip p <= 0.05/9 (50,000 draws, seed 3929000), and the 95% bootstrap interval (5000 resamples over lineages) of the ratio Clamp contrast / Real contrast has lower bound above 0.25.

H3, path closure: for total strain and hysteresis tension both, the attenuation of the Real contrast after adjusting for the two path mediators (within-lineage regression after centring within zone-multiset family) has a 95% bootstrap lower bound above 0.8.

Verdicts: UPTAKE_NOT_SOLE_PATH_CLOSED (H2 and H3); UPTAKE_SUFFICIENT_PATH_CLOSED (H3 without H2); UPTAKE_NOT_SOLE_PATH_OPEN (H2 without H3); INDETERMINATE (neither); INVALID_MACHINERY.

## Descriptive

All four features, ratios and intervals. A ratio above 1 means the effect is larger when uptake is clamped to full than under real dynamics, which would show that incomplete uptake in scrambled forms damps the order effect.

## Consequences and limits

- UPTAKE_NOT_SOLE_PATH_CLOSED: uptake rate does not explain the order effect; which zones are traversed in which order (through their flux and phase relations) does. The mechanism is then stated as: topology gates admission, the traversed path determines the memory, and the unexplained part of B2 double prime is path content.
- UPTAKE_SUFFICIENT_PATH_CLOSED: with uptake equated the effect vanishes, so uptake is the route; the partial result of B2 double prime reflected measurement of uptake by count.
- The Clamp condition forces transitions the gate structure does not offer, so it is an intervention on the substrate's own rule, and it is stated as such. It tests dependence on uptake, not behaviour of the natural system.
- No result is repaired by a second run on different seeds. Register 1.

## Execution

One job on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt`; results are committed to `results/B2TRIPLEPRIME.json` and `results/REPORT.md`. Smoke seeds 3986000 and above are not data. Frozen files and SHA-256 values as in the B2 prime registration.
