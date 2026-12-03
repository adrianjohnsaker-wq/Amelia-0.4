# Register 3: rewiring sweep from canonical to shuffled (dose-response)

Registered before the run. The commit of this file is the seal. Code: `flow9.py` (flow8 plus `rewired_edges(seed, beta)`, proc `rewire:<beta>`), `run9.py`, `analyze_register3.py`. Pinned sources unchanged.

## Question

Does novelty change smoothly along the topological path from the canonical Numogram (β = 0, the orange topology) to the degree-preserving shuffle (β = 1), and in which direction?

Registers 1 and 2 found that the shuffled topology gives more novel viable outputs per event than the canonical one. Register 3 asks whether that difference is a graded dose: does novelty rise in proportion to how far the topology has been rewired?

## Construction

- The path uses the same double-edge-swap stream and rejection rules as `shuffled_edges(seed)`. Only the number of attempts is scaled: `round(β · 20 · len(rest))`.
- Consequence: the rewiring at a smaller β is a prefix of the rewiring at a larger β. Every seed has one nested path.
- β = 0 gives the canonical orange edge set (cell C1). β = 1 gives `shuffled_edges(seed)` (cell C5).
- β is nominal. The realised dose (accepted swaps, fraction of canonical edges changed) is reported as descriptive.
- Checks run before sealing, on consumed seed 8200 and on the structural check at seeds 8810, 9000:
  - edge set at β = 0 equals orange, and at β = 1 equals `shuffled_edges` (all three seeds, structural);
  - simulation outputs at β = 0 equal `orange`, and at β = 1 equal `shuffled`, on seed 8200 (events, viable, novel viable, distinct outputs, gate evaluations: all identical).
  These checks are code checks. Seed 8200 is consumed and is not part of the test.

## Seeds and cells

- Seeds 8810–9209 (n = 400). Outside every consumed range (through 8809).
- Cells W00, W25, W50, W75, W100 (β = 0, 0.25, 0.5, 0.75, 1), desire on, live learning.

## Primary

- Per seed, the OLS slope of novel viable per event (nvp) on β across the five cells.
- Statistic: the mean slope over seeds, in nvp per unit β.
- Bootstrap over seeds: 10 000 resamples, `random.Random(12345)`, two-sided 97.5% percentile CI.
- **Prediction (fixed):** slope > 0.
- **Decision rules:**
  1. Supported: CI excludes 0 and the mean is > 0.
  2. Reversed: CI excludes 0 and the mean is < 0.
  3. Not resolved: CI includes 0.

## Secondary A (replication of the endpoint effect)

- Per seed, nvp(W100) − nvp(W00). This is the register 2 comparison (C5 − C1) on fresh seeds.
- Mean over seeds, bootstrap 97.5% CI as above.
- **Prediction (fixed):** > 0.
- Supported if the CI excludes 0 and the mean is > 0.

The two tests use 97.5% CIs (Bonferroni over two tests), so the family-wise level is 0.05.

## Descriptive (not tested)

Per β: mean nvp per event, viable per event, accepted swaps, fraction of canonical non-loop edges changed, and modularity Q, path length L, clustering C, cycles CYC. Also the shape of the curve: whether nvp is monotone in β within seeds. These are reported but do not decide anything.

## Sizing

- Smallest effect of interest: 0.00025 nvp per unit β (half the register 2 endpoint effect of +0.00051).
- Variability proxy: SD 0.00152 (register 2 paired SD of the endpoint difference, used as the per-seed slope SD under an approximately linear path).
- With n = 400 and a 97.5% two-sided CI (z = 2.24), the standard error is 0.0000760, and power at the smallest effect of interest is 0.85 (normal approximation). For comparison, n = 300 gives 0.73. The sizing figures are computed from these numbers, not carried over from earlier registers.

## Limits

- One nested path per seed. Other paths between the two topologies are not tested.
- The slope assumes an approximately linear response. A non-monotone or saturating curve can give a near-zero slope while the endpoints differ, so the descriptive curve is reported alongside.
- Novelty is the outcome. Viability is reported descriptively. Cost is not measured here; it is register 4.
- The analysis shows an association between rewiring dose and novelty under this model. It does not show mechanism.
