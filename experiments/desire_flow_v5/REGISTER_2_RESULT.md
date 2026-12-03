# Register 2 result: topological mechanism of the shuffle effect

Registration: `REGISTER_2_MECHANISM.md` (sealed in `be2e92b8`). Analyser: `analyze_register2.py` (committed before the run in `4fc20b50`). Data: `register2_8690-8809.jsonl` (120 seeds × 5 cells = 600 rows, complete, no duplicates). Output: `register2_analysis_8690-8809.txt`.

## Result

**The primary prediction is not resolved, and no secondary is supported.**

| Test | Predicted sign | Spearman ρ | 95% bootstrap CI | Decision |
|---|---|---|---|---|
| Primary: ΔQ vs Δnvp | < 0 | −0.096 | [−0.265, +0.071] | Not resolved |
| Secondary: ΔCYC vs Δnvp | < 0 | −0.090 | [−0.270, +0.093] | Not supported (Holm p = 1.0) |
| Secondary: ΔL vs Δnvp | < 0 | −0.001 | [−0.179, +0.181] | Not supported (Holm p = 1.0) |
| Secondary: ΔC vs Δnvp | < 0 | −0.024 | [−0.198, +0.152] | Not supported (Holm p = 1.0) |

Δ = C5 − C1 per seed. Δnvp = novel viable per event. Seeds 8690–8809, n = 120, bootstrap 10 000 resamples, seed 12345.

The mechanism the register tested is therefore not supported across seeds. Modularity, cycle count, path length and clustering differences between the shuffled and canonical topologies do not track the novelty difference between them.

## Outcome and topology

- Paired outcome: mean Δnvp = +0.00051 per event (paired SD 0.00152). The shuffled topology (C5) again gives more novel viable outputs per event than the canonical (C1) on these seeds, in the same direction as the register 1 finding.
- Mean ΔQ = −0.0394, ΔCYC = −6.2, ΔL = −0.019, ΔC = +0.054. The shuffle lowers modularity and cycle count, leaves path length almost unchanged, and raises clustering. This matches the preliminary seeds 8690–8700, so the topological signature is stable. It is the association with the outcome that fails.

## Method notes

- **Holm procedure.** The register says "Holm-adjusted CI excludes 0" without defining it. The analyser implements this as a two-sided bootstrap p-value per metric (2·min(P\*(ρ ≤ 0), P\*(ρ ≥ 0)), floor 1/10000), then Holm step-down across Q, CYC, L and C, supported if adjusted p < 0.05 with ρ < 0. The primary uses the unadjusted CI rule, as registered.
- **Sizing correction.** The register states power ≈ 0.9 at ρ = 0.25 with n = 120. A Fisher-z check gives ≈ 0.79 (two-sided α = 0.05). The null here is therefore less informative about small effects than the register implied: a true ρ of 0.25 would have been missed about one time in five. The decision rules were not changed. The corrected figure is recorded here, not in the sealed registration.
- The smoke test of the analyser was run on the earlier file `topology_test_8330-8389.jsonl` before the run. It was a code check only and is not reported as a result.

## Descriptive (not tested)

| Cell | Q | L | C | CYC | nvp/event | viable/event |
|---|---|---|---|---|---|---|
| C1 canonical | 0.190 | 2.108 | 0.443 | 27.0 | 0.00394 | 0.516 |
| C5 shuffled | 0.150 | 2.089 | 0.497 | 20.8 | 0.00445 | 0.453 |
| C7 open | 0.148 | 1.649 | 0.802 | 87.0 | 0.01555 | 0.520 |
| CC complete | 0.000 | 1.000 | 1.000 | 1545.0 | 0.07963 | 0.164 |

Pooled over C1 and C5 (n = 240), Spearman correlations of viable per event with the metrics were: Q +0.371, CYC +0.391, L +0.213, C −0.169. These are descriptive only. They pool two topologies that differ in every metric, so they mostly reflect the cell difference and cannot be read as a within-topology mechanism. They are candidate hypotheses for a later register, not evidence.

The open and complete topologies show the trade-off found in register 1: higher novelty per event comes with lower viability, and complete has the lowest viability (0.164).

## Limits

- The metrics were computed on the gate sets the runs use, not on the dynamics. An association across seeds would not establish causation even if it had been significant.
- The shuffle changes several properties at once, so no single metric isolates the cause.
- The primary correlates ΔQ with Δnvp across seeds. The outcome difference itself was not re-estimated against a null here; that estimate is the register 1 result.

## Next

Register 3 (rewiring sweep, canonical to shuffled) and register 4 (cost) follow in order. Each will be registered and sealed before any run. The register 3 dose-response primary is the paired slope of novelty against the rewiring fraction β. Register 3 uses seeds from 8810 onward.
