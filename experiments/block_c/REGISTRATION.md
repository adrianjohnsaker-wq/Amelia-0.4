# Block C registration: individuation, persistence and agency

Registered 10 December 2026, before any registered seed of this block was run. Branch `block-c-individuation-20261210`, based on the Block B result commit. Runner `experiments/block_c/run.py`; frozen runners are loaded unchanged and checked by SHA-256.

## Purpose and standing of the block

First core question: can a developed pattern be individuated, and does it make a difference to the substrate's future? Block B found that the Warp passage leaves a historical trace in ProcessFieldMemory that accumulates like a leaky integrator and is not form-specific (B2 FAIL). Under the registered outcome ladder, the paper therefore may not claim information as germ. Block C asks a different and weaker question that the ladder row for B2 failure leaves open: whether the accumulated history individuates a lineage and causally shapes its future behaviour. A pass supports history-based individuation and efficacy, not germination.

## Pattern, signature and release

A pattern is a developed lineage: a `DynamicNumogramProcess` started at zone seed mod 10 on the canonical topology and run for 128 steps on its own development tape (`p317.make_tapes`). Lineage `i` has seed 3980000 + i, for i = 0 to 191.

Its signature is the early and late window response (20 numbers: the ten WARP-T2 window metrics in each) of the frozen common-state release shell loaded with the lineage's ProcessFieldMemory and deformation tensor onto a fixed neutral base process, under a common 64-symbol probe (probe 0 for reference signatures, probe 1 for query signatures; seeds 3985000 and 3985001).

Re-identification matches a query signature to the nearest reference signature (Euclidean, per-feature standardised by the reference spread) after subtracting each set's cohort mean, which removes an offset shared by all lineages (probe change or common perturbation effect) and leaves individual deviation. Chance is 1/n. Permutation p values use 2000 random reassignments (seed 3987000).

## C1 Individuation

Reference: unperturbed lineage under probe 0. Queries, under probe 1: (a) state noise at multiplicative levels 0, 0.05, 0.1, 0.2, 0.4, 0.8 applied to tensor, strain history, hysteresis and the flux and coherence of every memory event (seed 3986000 + i); (b) continued private life for 1, 2, 4, 8, 16, 32, 64, 128 further steps on the lineage's own post tape. Persistence half-life is the first number of continued steps at which the re-identification rate falls to or below the midpoint between the rate at zero perturbation and chance (reported as beyond 128 if never).

PASS if re-identification exceeds the permutation null at p <= 0.01 for (1) zero perturbation (identity across probe change), (2) noise 0.2, and (3) eight steps of continued life. Absolute rates and the half-life are reported and are not part of the rule.

Secondary, descriptive: the canonical rates at noise 0.2 and at 16 continued steps on the first 96 lineages are ranked against the same rates on 24 degree-preserving rewires (frozen P3.17 generator, seeds 3988000 + j), re-identifying among the same 96 lineages.

## C2 Equifinality

Each lineage's most-used non-self arc (by transition count over its development) whose source has at least two open non-self out-gates is closed, and development is repeated from the same start on the same tape. Lineages with no such arc are excluded and counted. Route change is the first step at which the two zone paths differ; detour length is the number of steps from that point until the paths agree for four consecutive steps (censored at the end of development); re-merge fraction is reported.

Identity recovery: the lesioned lineage's signature (probe 1) is matched among the reference signatures (probe 0) of the lesioned lineages. The statistic is the proportion recovered with a changed route.

PASS if recovery exceeds the permutation null at p <= 0.01 on the 192 lineages and the same statistic on the first 96 lineages exceeds all 24 rewired-topology values (rank p 0.04), the rewires being lesioned by the same rule at one arc of 29. Recovery by the original route only is not counted: all lesioned lineages change route by construction.

## C3 Transplant and ablation (confirmatory)

Donors are the 192 developed lineages. The host is a fresh `DynamicNumogramProcess` (fresh zones, governor and phases, canonical topology) started at the donor's zone. Components transplanted from the donor are the memory object (event history, strain history, hysteresis), the deformation tensor, and the zone visit and transition counters (zone occupancy). The counters are diagnostic only in this substrate and do not enter the dynamics; this is stated rather than hidden. Arms:

- FULL: all components.
- TRANS_ABL: event history cleared (the transition record that drives the recent-event bias).
- MAG_ABL: strain history zeroed (the zone-wise accumulated strain that adds to the bias).
- BOTH_ABL: both cleared; hysteresis and tensor remain.
- NEUTRAL: blank memory, tensor 0.1, empty counters.
- SCRAMBLED: FULL with zone labels permuted by a fixed derangement per donor (seed 3987000 + i), magnitude-matched.
- ZERO0_DONOR: components from a lineage developed for 128 steps under constant input zone 0 (a developed state without pattern-bearing input).

Each host runs the same 64-symbol probe as the donor's native continued run (probe j = 3985010 + (i mod 8)). The donor orbit is the late-window response vector (ten metrics) of that native run. Distance to the donor orbit is the Euclidean norm of the per-metric standardised difference (scales are the pooled standard deviations over all arms and donors).

Tests, one-sided in the stated direction, 50,000 sign-flip draws, each at p <= 0.05/6 with mean in the stated direction and d_z >= 0.25:

1. FULL is closer to the donor orbit than SCRAMBLED (distance SCRAMBLED minus FULL > 0).
2. Ablation removes the effect: BOTH_ABL is farther than FULL (distance BOTH_ABL minus FULL > 0).

C3 PASS requires both; its confirmatory p is the larger of the two. NEUTRAL, TRANS_ABL, MAG_ABL, ZERO0_DONOR and NEUTRAL against SCRAMBLED are reported descriptively with d_z.

## C4 Anticipation

Each lineage runs its full 256-step tape (development then post) in windows of 32 steps. For each window w the pattern descriptor is six behavioural measures of the window path (zone entropy, transition entropy, distinct zones, distinct 4-grams, non-echo breadth, Warp occupancy); the target is the same six measures of window w + 1. Baselines: (S) substrate-state-only, the memory bias vector, hysteresis, strain history and tensor (31 numbers) at the end of window w; (M) lag-matched Markov surrogate, descriptors computed on a path of 32 steps sampled from a first-order Markov chain fitted to the lineage's own path up to the end of window w, started at the real window's first zone (seed 3989000 + i). Each predictor is a ridge regression (penalty 1, standardised) trained on lineages 0 to 95 and evaluated on held-out lineages 96 to 191 against the real next-window descriptor, error being the mean squared standardised error over targets and window pairs.

PASS if the lineage-level gain of the pattern descriptor over each baseline (baseline error minus pattern error) has a 95% bootstrap interval (2000 resamples of held-out lineages) with lower bound above zero for both baselines. Prediction is not agency; a pass supports only the anticipation criterion.

## Confirmatory family

C3 is a member of the six-test family (B2, B3i, C3, D1, D3, D4) tested at 0.05/6. C1, C2 and C4 are not members.

## Consequences for the paper

- C1 and C3 PASS: patterns individuated by accumulated history make a difference to the substrate's future; at most the claim of informational agency in the interventionist sense restricted to history (B2 failed, so not information as germ).
- C3 FAIL: the carried history does not move a naive host towards the donor orbit beyond a scrambled transplant; no agency claim.
- C2 FAIL: individuated identity is a function of the specific developmental route; no equifinality claim.
- C4 FAIL: descriptors add no forecasting information beyond Markov structure or state; no anticipation claim.
- All results are register 1.

## Seeds, execution, stopping

Lineages 3980000 + i; probes 3985000+; noise 3986000 + i; permutations 3987000+; rewires 3988000 + j; bootstrap 3989000+. Smoke tests use seeds from 3999000 and are not data. The workflow runs c1, c2, c3, c4 and two shards each of the C1 and C2 rewire nulls on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt`, then collates `BLOCKC.json` and `REPORT.md`. The first complete valid run is the result; a job that fails before any registered lineage completes may be repeated once. No result is repaired by a second run on different seeds.

## Frozen code

| File | SHA-256 |
| --- | --- |
| FullNumogram.py | b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8 |
| experiments/p316/DynamicNumogram.py | ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6 |
| experiments/p317/run.py | 1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3 |
| experiments/warp_t1/run.py | e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819 |
| experiments/warp_t2/run.py | 39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd |
