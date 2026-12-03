# Register 5: fan-out-only controls

Registered before the run. The commit of this file is the seal. Code: `flow10.py` (flow9 plus `degree_random_edges`, procs `rand_canon`, `rand_open`), `run10.py`, `analyze_register5.py`. Pinned sources unchanged.

## Question

The claims audit (`FINDINGS_CLAIMS_AUDIT.md`) left two questions open:

1. Does the open topology's high novelty and viability come from its out-degree alone?
2. Is the canonical Numogram's outcome reproduced by its out-degree alone, or does its wiring beyond out-degree matter?

The shuffle keeps every zone's out-degree and in-degree, and it still changes the outcome (register 1, register 3). So out-degree does not account for the canonical gap by itself. This register tests the complementary control: keep out-degree and drop the rest of the wiring.

## Controls

- **RC (canonical out-degree):** for each zone, the same out-degree as canonical (self-loops included), the same self-loop status per zone, and distinct uniformly random non-loop targets. The canonical weight multiset is randomly reassigned over the random edges.
- **RO (open out-degree):** the same, with the open topology's out-degrees, self-loops, and weight multiset (50 edges, 21 of them weight 0).
- Not preserved by the controls: the in-degree of each zone. The shuffle preserves in-degree; the controls do not. This is the difference the descriptive comparison against C5 reads.
- Checks before sealing, for seeds 8200, 9810, 10000, 10209: out-degree per zone equal to reference, self-loop status per zone equal to reference, weight multiset equal to reference, no duplicate edges. All passed. Simulation runs at seed 8200 completed (code check only, consumed seed, not part of the test).

## Cells and seeds

- Seeds 9810–10209 (n = 400). Outside every consumed range (through 9809).
- Cells RC, RO, C1 (canonical), C7 (open), C5 (shuffled, descriptive). Desire on, live learning.

## Outcomes

- nvp: novel viable per event.
- via: viable per event.

## Comparisons and equivalence margins

Paired by seed. Equivalence is the test of "explained": a difference inside a margin counts as "explained by out-degree". A difference is a statement of how far apart the outcomes are, not a test of zero.

| Comparison | Reference | Margin |
|---|---|---|
| A1: nvp(RO) − nvp(C7) | open, nvp 0.01555 | ±0.00155 (10%) |
| A2: via(RO) − via(C7) | open, viable 0.5195 | ±0.0520 (10%) |
| B1: nvp(RC) − nvp(C1) | canonical, nvp 0.00394 | ±0.00039 (10%) |
| B2: via(RC) − via(C1) | canonical, viable 0.5163 | ±0.0516 (10%) |

Margins are fixed from the register 2 reference means (C7 and C1 on seeds 8690–8809). They are inputs to the decision, and they are not recomputed from this run.

Bootstrap over seeds, 10 000 resamples, `random.Random(12345)`, two-sided 98.75% percentile CI for each comparison (Bonferroni over four).

Classification of a comparison:
- **WITHIN:** the CI lies inside (−margin, +margin).
- **DIFFERS:** the CI excludes 0 and is not inside the margin.
- **UNRESOLVED:** otherwise.

## Claims and decision rules

1. **Open outcome explained by out-degree:** supported if A1 and A2 are both WITHIN. Otherwise not supported.
2. **Canonical outcome explained by out-degree:** supported if B1 and B2 are both WITHIN. Otherwise not supported.

Neither claim is evaluated as "the difference is zero". A WITHIN result means the difference is smaller than 10% of the reference value, with 98.75% confidence.

## Predictions

No directional prediction is registered for these claims. The register 2 and 3 results and the claims audit are the basis for reading the outcome; they are not a forecast for this run.

## Descriptive (not tested)

- Means of nvp and via for all five cells.
- For RC and RO: the loop count, out-degree check and weight check, as run-time confirmation.
- Comparison of RC and RO against C5 on both outcomes, to show whether in-degree preservation (C5) is the difference when out-degree alone is kept (RC, RO).

## Sizing

- The per-seed SD of each difference is approximated from the register 2 per-seed SDs, using the larger of the reference and the shuffle cell, times √2 (independence across cells, a conservative assumption). For nvp: canonical 0.00157, open 0.00369. For viable: canonical 0.108, open 0.030.
- At n = 400 and z = 2.50 (98.75% two-sided), the CI half-widths are at most 0.00020 for canonical nvp (margin 0.00039), 0.00046 for open nvp (margin 0.00155), 0.0136 for canonical viable (margin 0.0516), and 0.0038 for open viable (margin 0.0520). The CIs fit inside the margins if the true difference is small, so the equivalence reading is well-powered at this n.

## Limits

- The controls keep out-degree and self-loops per zone, not in-degree. A WITHIN verdict on out-degree says that out-degree (with loops) is sufficient for the outcome within the margin; it does not say that in-degree or the specific targets are irrelevant.
- The random-target draws are one sample of each control per seed. Other random-graph families are not tested.
- The margins are conventions (10% of the reference). A different margin would give a different verdict, and this is stated in advance so that no margin is chosen after the result.
- Novelty and viability are the registered outcomes. Viability is measured by the v5 criterion, which is a modelling choice.
