# Block B registration: germinality with the Warp passage as germ

Registered 10 December 2026, before any registered seed of this block was run. Branch `block-b-germinality-20261210`. The runner is `experiments/block_b/run.py`; frozen runners are loaded unchanged and their SHA-256 values are checked at run time and in the workflow preflight.

## Purpose

First core question: does information possess an efficacy of its own? In this substrate the candidate germ is a finite topological event, the Warp (3::6) passage, because Phase 1 showed that ProcessFieldMemory carries a portable trace of it (A2) and earlier blocks showed no form-specific effect of external input streams (P3.23 to P3.25). Block B asks three questions about that germ. B1: how does the trace scale with the length of the passage (threshold, leaky integration or proportional drive)? B2: does the trace depend on the order-structure of the passage inputs, beyond their zone frequencies? B3: does it depend on the topology that produced it?

## Gate

Block B proceeds under Gate 1 as amended: A2 PASS (`experiments/phase1/results/GATE1.json`) and A4b PASS (`experiments/phase1/results_a4b/A4b.json`). The workflow preflight reads both files. Claims are limited to paired effects of at least d_z 0.25 (standard deviations of the paired difference); effects between 0.20 and 0.25 are inconclusive whatever their p value. The original A4 FAIL stays on record.

## Lineages

Candidate lineage `i` uses seed 3960000 + i, for i = 0, 1, 2, ... in order. A candidate is eligible if (1) `warp_t1.first_entry` finds a natural first Warp entry with a non-Warp alternative, (2) at least 31 further tape symbols follow the entry, and (3) the matched non-Warp passage of 32 events can be run. The first 192 eligible candidates, up to at most 400 candidates, form the lineage set. If fewer than 192 are eligible the block reports `INSUFFICIENT_LINEAGES` and no test is evaluated.

Every lineage supplies the pre-entry process state, the entry input and target, and 31 following inputs (32 passage inputs including the entry). One release probe of 64 symbols per lineage is drawn from the lineage's Markov matrix (seed 3965000 + i) with rejection of any probe sharing a 4-gram with any passage input sequence used in B1 or B2. All arms of a lineage share that probe. The release assay is the frozen WARP-T2 common-state release shell; the response is the late window (steps 32 to 63) of ten metrics (zone entropy, transition entropy, distinct zones, distinct 4-grams, non-echo breadth, Warp occupancy, bias magnitude, activation concentration, hysteresis, strain mass).

## B1 Passage-length dose-response

Passage length is the number of passage events including the forced entry: 1, 2, 3, 5, 8, 13, 21, 32. For each length a real Warp passage (forced entry, then the following inputs under the real dynamics) and a matched non-Warp passage of the same length and inputs are run, and the resulting PFM and tensor are released. A pre-entry baseline arm carries the unchanged pre-entry state.

Effect magnitude E(L) is the mean over lineages of the Euclidean norm of the standardised difference between the late response after a length-L Warp passage and the baseline response, with per-metric scales equal to the pooled standard deviation over all B1 responses. E'(L) is the same for the matched non-Warp passage.

Checks and decision rule:

1. Responsive: the registered conjunction (multivariate sign-flip p <= 0.05/6 and a Holm-adjusted component <= 0.05, 50,000 draws) for 32-event Warp passage against baseline. If not responsive the verdict is `NO_RESPONSE` and the fits are not interpreted.
2. Specific (reported): the same conjunction for 32-event Warp passage against 32-event matched non-Warp passage.
3. Model comparison on E(L) by AICc over eight points: linear through the origin (`lin`, 1 parameter), saturating exponential A(1 - exp(-L/tau)) with tau on a 60-point geometric grid from 0.5 to 64 (`exp`, 2 parameters), and Hill function A L^h / (K^h + L^h) with h in {1.5, 2, 3, 4, 6} and K on a 40-point geometric grid from 1 to 32 (`hill`, 3 parameters). Amplitudes are least squares. 1000 bootstrap resamples of lineages (seed 3974000) give the fraction of resamples in which each model has the lowest AICc, and the fraction in which `hill` beats both others by at least 10.
4. Verdict, in this order: `GERMINATION_THRESHOLD` if responsive, the clear-margin fraction is at least 0.95, and the full-data Hill fit has h >= 2 and 2 <= K <= 21; `PROPORTIONAL_DRIVE` if `lin` is best in at least 95% of resamples; `LEAKY_INTEGRATION` if `exp` is best in at least 95%; otherwise `INDETERMINATE`.

Interpretation caution fixed in advance. The ProcessFieldMemory decays at 0.96 per event, so saturation with passage length is expected from leaky integration alone. Saturation does not by itself support germination. Only a threshold response (an interior half-saturation point with steepness at least 2, clearly preferred to the integrator) is read as germination in the sense of the outline; a concave integrator curve is reported as leaky integration of a history, which is the weaker reading.

## B2 Form specificity

Six intact forms are gate walks of eight symbols along the canonical Numogram (no self-loops, at least five distinct zones, pairwise distinct zone multisets), generated from seed 3970000. Each has an order-scrambled twin with the identical zone multiset, at least six positions changed, at most two adjacent pairs that are canonical gates, and different from every other form. Forms are global and identical across lineages. Each form is applied as the passage inputs after the forced natural entry, under the real dynamics, then released.

Decoding is leave-one-lineage-out nearest-centroid classification of form identity (six classes, chance 1/6) from the standardised, within-lineage-centred late-response vector, done separately for intact and scrambled forms. Per-lineage accuracy is the fraction of the six forms correctly classified.

Tests, both at p <= 0.05/6:

1. Intact decoding exceeds a label-permutation null (5000 within-lineage permutations, seed 3972000).
2. Order effect: per-lineage accuracy of intact minus scrambled is greater than zero by a two-sided paired sign-flip test (50,000 draws), with d_z >= 0.25.

B2 PASS requires both; its confirmatory p is the larger of the two. Scrambled-form decoding against its own permutation null is reported descriptively.

Interpretation caution fixed in advance. The first six response metrics are discrete behavioural measures and are expected to be insensitive to form; decoding will rest on the continuous memory-derived metrics (bias magnitude, activation concentration, hysteresis, strain mass). A pass shows that the order-structure of the germ is recoverable from the released state and that intact walks are more distinguishable than their scrambles. It does not by itself show that the form organises later behaviour.

## B3 Topology dependence (narrowed form)

Earlier tests of canonical-topology privilege against degree-preserving rewires failed (P3.15, P3.16, P3.20, P3.21, P3.23 to P3.26). The registered claim is therefore narrowed to the 3::6 terminality.

**B3i (confirmatory).** Same lineages. Arm CANON is the real 5-event Warp passage. Arm OPEN is the same forced entry followed by the minimal two-edge target swap that breaks 3::6 terminality (the frozen `open_warp_after_entry`), then the same four inputs under the opened dynamics. Both are released identically. PASS if the registered conjunction (multivariate p <= 0.05/6, Holm-adjusted component <= 0.05) holds and at least one surviving component has |d_z| >= 0.25. The fraction of open passages that leave the Warp pair is reported; a large fraction means the contrast partly measures the trajectory the topology permits, which is the claim, not a confound.

**B3ii (secondary, descriptive).** The first 48 lineages' seeds are re-entered under 99 degree-preserving rewires (seeds 3976000 + j, the frozen P3.17 rewire generator), with the first natural entry into zone 3 or 6, a 5-event passage and release, as for the canonical case. Trace magnitude is the mean standardised distance between the passage response and the pre-entry baseline response, with scales taken from the canonical arms. A rewire is valid if at least 24 lineages enter the pair. The rank p value is (1 + number of valid rewires at or above canonical) / (1 + number of valid rewires). It is reported, not part of the confirmatory family; the minimum attainable value is about 0.01.

## Confirmatory family

B2, B3i, C3, D1, D3 and D4 form the confirmatory family at 0.05 with six members; each is tested at 0.05/6 (about 0.0083). B1 and B3ii are not members.

## Outcomes and their consequences for the paper

- B1 `GERMINATION_THRESHOLD`: the outline's germ claim has a dose-response signature. `LEAKY_INTEGRATION` or `PROPORTIONAL_DRIVE`: the passage acts as an accumulating history, reported as such. `NO_RESPONSE` or `INDETERMINATE`: no dose claim.
- B2 PASS: form specificity in the order-structure of the germ is recoverable. B2 FAIL: the substrate responds to the event and its length, not to the order-structure of what passes through it, consistent with P3.23 to P3.25.
- B3i PASS with B3ii canonical not exceeding rewires: the diagram claim narrows to terminality of one pair, with no privilege of the canonical graph. B3i FAIL: topology contributes nothing portable beyond the entry already accounted for in A2.
- All results are register 1. Inference to information agency (register 2) is made only in the synthesis (Block E) and only from the registered verdicts.

## Seeds

Lineages 3960000+i; probes 3965000+i; forms 3970000+; permutations 3972000; bootstrap 3974000; rewires 3976000+j; multivariate tests 3978000+. Smoke tests use seeds from 3999000 and reduced sizes and are not data.

## Execution and stopping

The workflow runs B1, B2, B3i and two shards of B3ii on GitHub Actions, Python 3.12, from the commit named in `experiments/block_b/SEALED_REGISTRATION_SHA.txt`, then collates `BLOCKB.json` and `REPORT.md`. The first complete valid run is the result. A job that fails before any registered lineage completes may be repeated once. No result is repaired by a second run on different seeds.

## Frozen code

| File | SHA-256 |
| --- | --- |
| FullNumogram.py | b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8 |
| experiments/p316/DynamicNumogram.py | ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6 |
| experiments/p317/run.py | 1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3 |
| experiments/warp_t1/run.py | e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819 |
| experiments/warp_t2/run.py | 39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd |
