# Block B2 prime registration: state-level test of diagrammatic (gate-validity) efficacy

Registered 10 December 2026, before any registered seed of this test was run. Branch `block-b2prime-20261210`, cut from the Block E commit. Runner `experiments/block_b2p/run.py`; it loads the Block B runner and the frozen runners unchanged. Chosen by Adrian after the instrument audit (`experiments/audit/`).

## Why this test exists, and how it relates to B2

B2 asked whether the identity of a passage form can be decoded across lineages from the behavioural late release. It failed, and that result stands as registered. An exploratory audit on unregistered seeds (3999xxx, 48 lineages; commit 89a0e30) found that (i) at the memory-state level a form lies about as far from its own same-multiset scramble as from a different form, so order changes the state, and (ii) a gate-valid ordering differs from a same-multiset scramble in total strain and hysteresis consistently across lineages (d_z about 0.87). B2 prime tests that suggestion prospectively on fresh seeds. It is not a repair of B2: it asks a different question (does respecting the diagram's gates make a systematic difference to the memory state) at a different level (state, not behaviour), with a paired within-lineage design. Both results are reported.

The audit shaped the choice of contrast, the four state features and the expected direction. That is stated here and the direction replication is part of the pass rule.

## Design

Lineages: the Block B lineage builder (entry, pre-state, 32 passage inputs, probe), fresh registered seeds 3940000 + i, probe seeds 3945000 + i, 192 lineages (maximum 400 candidates). Forms (generated from seed 3950000): 12 gate-valid walks of eight symbols on the canonical Numogram (no self-loops, at least five distinct zones, pairwise distinct zone multisets). For each valid walk, 4 scrambles with the identical zone multiset (at least six positions changed, at most two adjacent pairs that are canonical gates) and 2 partial orderings (at least four positions changed, three to five adjacent gate pairs). All forms are global and identical across lineages and are applied as the passage inputs after the forced natural entry, under the real dynamics.

Measure: four features of the memory state immediately after the passage, with no behavioural release: total strain (sum of zone strain history), hysteresis tension, mean absolute bias, and strain concentration (HHI of zone strain).

Per lineage, primary difference D = mean over the 12 valid forms minus mean over the 48 scrambles.

## Decision rule

Alpha = 0.05/7 (B2 prime is added to the six-test confirmatory family, which is therefore corrected over seven tests).

1. Primary: paired multivariate sign-flip over the four features (sum of squared standardised mean differences, 50,000 draws, seed 3952000), p <= 0.05/7; and at least one feature among total strain and hysteresis tension with Holm-adjusted component p <= 0.05, positive mean and d_z >= 0.25 (replication of the audited direction).
2. Negative control: scramble set A (first two scrambles of each valid form) minus scramble set B (the other two), same statistic; the control is satisfied if the multivariate p > 0.05. If the control fails, a difference between valid and scrambled orderings cannot be attributed to gate-validity.

Verdicts: PASS (1 and 2), NOT_VALIDITY_SPECIFIC (1 met, 2 not met), FAIL (1 not met).

## Descriptive (reported, not decision-bearing)

Dose-response: within lineage, Spearman correlation across all 84 forms between number of adjacent gate pairs and each feature after centring within zone-multiset family; mean rho and two-sided sign-flip p. Behavioural: valid minus scrambled in the late release (ten WARP-T2 metrics), multivariate p and Holm components, to document whether any state-level difference reaches behaviour.

## Consequences

- PASS: gate-validity of the passage ordering (respecting the diagram's relations) has a systematic effect on ProcessFieldMemory state beyond zone content and beyond arbitrary reordering. This is the first positive support for diagrammatic efficacy in the substrate and is stated at that level only. It does not license germination, information as germ or any behavioural claim; the behavioural result is reported beside it.
- NOT_VALIDITY_SPECIFIC: order matters at state level but not specifically through the diagram's gates.
- FAIL: the audit finding does not replicate, and the state-level sensitivity is withdrawn as an exploratory artefact.
- No result is repaired by a second run on different seeds. Register 1.

## Seeds, execution, stopping

Lineages 3940000, probes 3945000, forms 3950000, sign-flips 3952000. Smoke tests use 3989000 and above and are not data. The workflow runs once on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt` and commits `results/B2PRIME.json` and `results/REPORT.md`. The first complete valid run is the result.

## Frozen code

FullNumogram.py b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8; experiments/p316/DynamicNumogram.py ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6; experiments/p317/run.py 1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3; experiments/warp_t1/run.py e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819; experiments/warp_t2/run.py 39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd. The Block B runner (`experiments/block_b/run.py`) is committed and unchanged since the Block B result.
