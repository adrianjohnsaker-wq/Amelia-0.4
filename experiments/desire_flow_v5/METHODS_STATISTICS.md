# Statistical methods and reporting

Every rule below is fixed in the sealed registration of the register it governs. This document collects those rules. It does not change any of them. Where a rule was registered in a result document, that document governs.

## 1. Inferential unit

The seed is the unit of inference. Each seed yields one run per condition, and comparisons are paired by seed. Runs within a seed are not treated as independent. The number of seeds is n in every register.

## 2. Confidence intervals

Unless a register says otherwise:

- Statistic: the mean over seeds of the per-seed quantity (a paired difference, a slope, a half-rise location, or a correlation, as registered).
- Interval: two-sided percentile bootstrap over seeds. Resamples: 10 000. Generator: `random.Random(12345)`. The interval is the lower and upper percentiles of the resampled statistics: the 2.5th and 97.5th for 95%, the 1.25th and 98.75th for 97.5%, and the 0.625th and 99.375th for 98.75%. In code, for B = 10 000 these are the sorted elements at indices 250 and 9 749 (95%), 125 and 9 874 (97.5%), and 62 and 9 936 (98.75%). The 98.75% rule is a Bonferroni split over four comparisons, so each is evaluated at its own level.
- Level depends on the register's multiplicity rule (§4).

No parametric interval is used for any reported result.

## 3. Registered statistics by register

| Register | Seeds | Inferential statistic | Level | Source |
|---|---|---|---|---|
| R1 | 8570–8689 (n = 120) | H1 (primary): paired CC − C7 in nvp. Topology test (seeds 8330–8389): paired C1 − C5 | 95% | `REGISTER_1_COMPLETE_GRAPH.md`, `REGISTER_1_RESULT.md`, `TOPOLOGY_TEST_RESULT.md` |
| R2 | 8690–8809 (n = 120) | Spearman ρ across seeds, modularity and three secondaries | 95%; Holm across four metrics | `REGISTER_2_MECHANISM.md`, `analyze_register2.py` |
| R3 | 8810–9209 (n = 400) | per-seed OLS slope of nvp on β over five cells; endpoint difference W100 − W00 | 97.5% (two tests, Bonferroni) | `REGISTER_3_REWIRING.md`, `analyze_register3.py` |
| R4 | 9210–9809 (n = 600) | marginal economy E = 1000·(nvp(cell) − nvp(C2)) / cost(cell) and comparisons | 97.5% | `REGISTER_4_COST.md`, `analyze_register4.py` |
| R5 | 9810–10209 (n = 400) | paired differences for the four out-degree comparisons, with equivalence margins (§5) | 98.75% (Bonferroni over four) | `REGISTER_5_FANOUT.md`, `analyze_register5.py` |
| R6 | 10210–11009 (n = 800) | β₅₀, F(0.02), β₉₀ on the rewiring path (§6) | 95% | `REGISTER_6_BREAKPOINT.md`, `analyze_register6.py` |
| R7 | 11010–11409 (n = 400) | D = Δ1 − ½Δcum (§7) | 95% | `REGISTER_7_SINGLE_SWAP.md`, `analyze_register7.py` |

Exact point estimates and interval bounds are given in each result document. The analysis scripts regenerate them from the per-seed data files listed in `REVIEW_INDEX.md`.

## 4. Multiplicity

- R2: Holm step-down across the four metrics (modularity Q, cycles CYC, path length L, clustering C). A secondary is supported only if its Holm-adjusted p-value is below 0.05 with ρ < 0 (the analyser's implementation of "Holm-adjusted CI excludes 0"; see `REGISTER_2_RESULT.md`).
  - Per-metric p-value: two-sided bootstrap over seeds, 10 000 resamples, `random.Random(12345)`: p = min(1, 2·min((#{ρ* ≤ 0} + 1)/(B + 1), (#{ρ* ≥ 0} + 1)/(B + 1))).
  - Holm adjustment: sort the raw p-values ascending; for the k-th (k = 0…3) multiply by (4 − k) and cap at 1; take the running maximum over the sorted sequence (the standard step-down monotonicity).
  - Exact values (seeds 8690–8809, n = 120, reproduced by `analyze_register2.py`):

    | Metric | ρ | 95% CI | raw p | raw × (4 − k) | Holm p |
    |---|---|---|---|---|
    | Q (primary metric, reported on the Holm family) | −0.096 | [−0.265, +0.071] | 0.2718 | 1.087 → 1 | 1.0000 |
    | CYC | −0.090 | [−0.270, +0.093] | 0.3354 | 1.006 → 1 | 1.0000 |
    | C | −0.024 | [−0.198, +0.152] | 0.7863 | 1.573 → 1 | 1.0000 |
    | L | −0.001 | [−0.179, +0.181] | 0.9965 | 0.9965 | 1.0000 (running maximum) |

    No secondary is supported. The L value is 0.9965 before monotonicity and 1.0000 after it. Under the standard step-down, the earlier steps carry the maximum of 1.0.
- R3: two tests, each at 97.5%. The family-wise level is 0.05.
- R5: four comparisons, each at 98.75%. The family-wise level is 0.05.
- R6: one primary (β₅₀) at 95%. F(0.02) and β₉₀ are descriptive and carry no inference.
- R7: one primary (D) at 95%. Per-swap viability and novelty contrasts are descriptive, not corrected, and not claimed.
- Registers 1–4 and 7 secondaries: reported with their registered intervals and without further correction. Where a secondary was not registered as a test, it is labelled descriptive.

## 5. Equivalence (R5)

- The margins are 10% of a reference value taken from register 2 (seeds 8690–8809), not from R5's own data:
  - A1 nvp(RO) − nvp(C7): reference open nvp 0.01555, margin ±0.00155.
  - A2 viable(RO) − viable(C7): reference open viable 0.5195, margin ±0.0520.
  - B1 nvp(RC) − nvp(C1): reference canonical nvp 0.00394, margin ±0.00039.
  - B2 viable(RC) − viable(C1): reference canonical viable 0.5163, margin ±0.0516.
- Rule: WITHIN if the 98.75% interval lies inside (−margin, +margin); DIFFERS if the interval excludes 0 and is not inside the margin; otherwise UNRESOLVED.
- WITHIN means the difference is smaller than the margin with 98.75% confidence. It does not mean the difference is zero, and no result is reported as a test of zero.

## 6. R6: half-rise point and sharpness

- Per seed, nvp at β ∈ G = {0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25}. Plateau reference: nvp at β = 1.
- Pooled means m_β; rise fraction F(β) = (m_β − m₀) / (m₁ − m₀).
- β₅₀ is the first grid crossing of F ≥ 0.5, with F(0) = 0, linearly interpolated between grid points. β₉₀ uses level 0.9 in the same way.
- Interval for β₅₀: percentile bootstrap over seeds, 95%, as in §2.
- Rule: SHARP if the upper bound ≤ 0.05; GRADUAL if the lower bound ≥ 0.075; UNRESOLVED otherwise.
- Grid spacings: 0.02 (0 → 0.02), 0.03 (0.02 → 0.05), 0.05 (0.05 → 0.10, 0.10 → 0.15, 0.15 → 0.20, 0.20 → 0.25). The plateau reference is β = 1, a separate cell.
- **Non-monotone grid.** F exceeds 1 at β = 0.15 (1.092) and β = 0.20 (1.024), so the pooled curve overshoots the plateau reference before settling. This is reported, not removed. The estimator uses only the first crossing of 0.5, so the overshoot does not affect β₅₀.

## 7. R7: first-swap contrast

- Primary: D(s) = Δ1(s) − ½Δcum(s), where Δ1(s) = v(S1) − v(C1) and Δcum(s) = v(B02) − v(C1), with v = viable per event.
- Analysable seed: S1 is valid on canonical, and the first accepted swap of the rewiring stream falls within the β = 0.02 prefix (10 attempts). The rule requires at least 380 analysable seeds of 400.
- Observed: 395 of 400 analysable; 5 excluded because the first accepted swap falls after attempt 10. S1 was valid on all 400 seeds.
- Rule: SUPPORTED if the 95% interval for mean D lies wholly below 0; REFUTED (spread) if wholly above 0; UNRESOLVED otherwise.
- Descriptive, not tested: Δk and nk for k = 1–6 on valid seeds, with 95% intervals and exclusion counts. These are not corrected for multiplicity and are not claimed.

## 8. What the statistics do not establish

- A confidence interval that excludes 0 for a registered primary is a statement about the sampled seeds and the model, not about the diagram.
- Equivalence within a margin is a statement about that margin. A different margin would give a different verdict, which is why the margins were fixed before each run.
- No register tests a discontinuity. A SHARP verdict at grid resolution does not exclude a steep continuous change inside the grid interval.
