# Block G1 registration: germination in the metastable regime

Registered 10 December 2026, before any registered seed of this test was run. Branch `block-g1-20261210`, cut from the B2 triple prime result commit. Runner `experiments/block_g1/run.py`; frozen Python substrate files as in the B2 prime registration. Requested by Adrian ("the metastable-regime germination test"). Addresses Q1 (does information possess agency) through the mechanism of triggering; Q2 does not enter.

## Background and what exploration showed

B1 tested threshold against leaky integration in a regime with a single attractor, so it could not show germination, which needs a metastable regime. The canonical substrate has one: the trap {3,6} (gates 3 to {3,6}, 6 to 3) absorbs, and canonical first passage is 23 steps. Under random phase permutations of the ten zones the substrate often sits for 100 to 1,400 steps in a wandering cycle (for example {1,7,8,9}) before it falls into the trap. The wandering cycle is therefore a metastable state and the first-passage time T is its lifetime. Exploration on unregistered seeds (3995000 to 3998999, smoke seeds 3990000 to 3990059; none of them is data) showed: free running is deterministic; an input acts only by choosing a different open gate at one step (a +0.35 bonus among open-gate targets), so only a path deflection can have any effect; single deflections healed exactly (T unchanged) in about 60 percent of cases and shifted T by 50 or more steps in about 25 percent, with few intermediate cases; and the large-effect indicator over increasing doses was step-like within a unit although the pooled curve over doses was graded. The registration tests whether this holds on new seeds. Sensitivity to perturbation is generic to a deterministic system with a basin boundary, so the finding, if it holds, is a property of the substrate and not evidence that the Numogram topology is special.

## Design

Lineages: phase vectors from `random.Random(3930000 + i).uniform(0, 2 pi)` for ten zones, start zone 0, i = 0, 1, ... in order. A lineage passes the metastability screen if the free-run first passage into {3,6} falls in 80 to 1,400 steps (horizon 1,500). Draw until 192 lineages pass or 1,000 draws are used (verdict REGIME_ABSENT if fewer pass). The pass count is reported.

Units: each lineage has seven onsets (free steps 10, 16, 22, 28, 34, 40, 46). At an onset the process state is snapshotted. For each dose d in (1, 2, 3, 4, 6, 8) a deflecting germ of d inputs is applied: at each step the input is the lowest-numbered open-gate target other than the natural next zone, then the process runs free to first passage. Effect dT = T(germ) minus T(baseline). A dose is large if |dT| is 50 or more. A unit is eligible if the first deflection was followed (the zone reached equals the input). A lineage enters the analysis if it has at least three eligible units.

Machinery check: for every unit the reinforcing germ (input equal to the natural next zone, doses 1 and 8) must leave T exactly unchanged. If not, the verdict is INVALID_MACHINERY.

## Decision rule (10th and 11th confirmatory tests; alpha = 0.05/11 for each)

G1, unit-level threshold: for each eligible unit let M be 1 if the large indicator is non-decreasing across the six doses, and let the null be 1 / C(6, m) with m the number of large doses (exact under dose labels exchangeable within the unit; 1 when m is 0 or 6). Lineage mean of M minus null over eligible units must exceed zero with one-sided paired sign-flip p <= 0.05/11 (50,000 draws, seed 3939000).

G2, all-or-none outcome classes: Sarle's bimodality coefficient of log(1 + |dT|) for dose 1 over eligible units must exceed 0.555 with the lower bound of its lineage-bootstrap interval (10,000 resamples, seed 3938000, one-sided at 0.05/11) above 0.555.

Verdicts: GERMINATION_UNIT_THRESHOLD_ALL_OR_NONE (G1 and G2); UNIT_THRESHOLD_ONLY; ALL_OR_NONE_ONLY; INDETERMINATE; INVALID_MACHINERY; REGIME_ABSENT.

## Descriptive (not tested)

Dose-1 class shares (healed, 1 to 49, 50 or more); the pooled curve of P(large) by dose; the dose-1 uptake rate; the median |dT| of large dose-1 effects (amplification); the metastability pass rate and the canonical first passage.

## Consequences and limits

- GERMINATION_UNIT_THRESHOLD_ALL_OR_NONE: small deflections either heal or are amplified into a lasting change in lifetime; each unit has a critical dose; the pooled graded curve then reflects heterogeneity of thresholds (register 2). The mechanism is canalisation below threshold and a self-sustained transition above it. It shows triggering by a routing input; it does not show that the input carries information in any sense beyond route selection, and it does not show Numogram specificity.
- Doses are nested (a larger dose contains the smaller), so monotonicity is partly built in; G1 is judged against the exact exchangeable null, not against independence, and the limit is stated.
- The germ is the lowest-numbered alternative, not a content-bearing form; structure-specificity of germs (form versus scramble) is not tested here.
- No result is repaired by a second run on different seeds. Register 1.

## Execution

One job on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt`; results are committed to `results/G1.json` and `results/REPORT.md`.
