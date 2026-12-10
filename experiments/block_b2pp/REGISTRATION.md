# Block B2 double prime registration: input-uptake mediation of the order effect

Registered 10 December 2026, before any registered seed of this test was run. Branch `block-b2pp-20261210`, cut from the B2 prime result commit. Runner `experiments/block_b2pp/run.py`; it loads the B2 prime runner (forms, state features) and the Block B lineage builder unchanged.

## Why this test, and what it follows

B2 prime found, prospectively, that gate-valid orderings shift the memory state (total strain, hysteresis tension) relative to same-content scrambles, but its negative control (two scramble sets) also differed, so the effect was not attributable to gate-validity as such. Reading the substrate's step rule gives a candidate mechanism. An input zone enters the transition score (a bonus of 0.35) only for a candidate target among the open gates leaving the current zone. An input the current zone cannot reach has no effect on the choice. A form that follows the Numogram's gates is therefore taken up more often than one that does not, and uptake changes which transitions occur and so what the memory records. If so, the diagram constrains which input differences can make a difference (a Batesonian reading), and the apparent gate effect and the arbitrary-order effect in the control are one effect: uptake. B2 double prime tests that mechanism directly. It asks a mechanism question; it does not revisit the B2 or B2 prime verdicts, which stand.

The mechanism was proposed after the B2 prime result and after reading the code; that is stated here.

## Design

New registered seeds: lineages 3930000 + i, probes 3935000 + i, forms 3938000, sign-flips 3939000; 192 lineages. Forms are the B2 prime construction regenerated on the new form seed (12 gate-valid walks of eight symbols, each with 2 partial and 4 scrambled orderings of the same zone multiset), applied exactly as in B2 prime. For every lineage and form the runner replays the passage with logging, which is checked to reproduce `passage_real` state exactly on three forms of the first lineage, and records **uptake** = the number of the eight inputs the substrate followed (the zone it moved to equals the input zone). Features are the four B2 prime state features.

Per lineage: raw contrast d = mean over valid forms minus mean over scrambles, for each feature; delta-uptake = mean uptake of valid minus scrambles; slope b = within-lineage regression of the feature on uptake across all 84 forms after centring both within zone-multiset family; adjusted contrast = d minus b times delta-uptake.

## Decision rule (D = 8th test; alpha = 0.05/8)

All of the following, for the two features that carried B2 prime's primary effect (total strain and hysteresis tension):

1. Valid forms are followed more than scrambles: mean delta-uptake > 0, one-sided sign-flip p <= 0.05/8.
2. Uptake predicts the feature: mean slope > 0, two-sided sign-flip p <= 0.05/8 (50,000 draws, seed 3939000).
3. Attenuation, 1 minus (mean adjusted contrast / mean raw contrast), has a 95% bootstrap lower bound (5000 resamples over lineages) above 0.5.

Verdicts: MEDIATED (1, 2 and 3 for both features); PARTIALLY_MEDIATED (1 and 2 for both, 3 not met for at least one); NOT_MEDIATED (otherwise).

## Descriptive

All four features' contrasts, slopes and attenuation, with intervals.

## Consequences and limits

- MEDIATED: the order effect on ProcessFieldMemory is carried by input uptake through the gate structure. The paper may state a mechanism for diagrammatic constraint on efficacy: the topology decides which differences are admitted. It still licenses nothing about germination or behavioural decodability.
- PARTIALLY_MEDIATED: uptake accounts for part of the effect; other order-dependent routes (recency of zone visits, strain accumulation timing) remain.
- NOT_MEDIATED: uptake does not explain the order effect; the mechanism is dropped.
- The test is statistical mediation by a linear within-lineage slope, not an intervention on uptake, and cannot rule out a common cause of uptake and state. This is stated in advance.
- No result is repaired by a second run on different seeds. Register 1.

## Execution

One job on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt`; the result is committed to `results/B2DOUBLEPRIME.json` and `results/REPORT.md`. Smoke seeds 3987000 and above are not data. Frozen files and their SHA-256 values as in the B2 prime registration; the B2 prime runner and the Block B runner are committed and unchanged.
