# Register 4 result: cost of processing (economy claim)

Registration: `REGISTER_4_COST.md` (sealed in `ba489191`). Analyser: `analyze_register4.py` (committed before the run). Data: `register4_9210-9809.jsonl` (600 seeds × 5 cells = 3000 rows, complete, no duplicates). Output: `register4_analysis_9210-9809.txt`.

## Registered result

**The economy claim is refuted.** On the registered marginal economy measure, the sparse canonical Numogram is less economical than both the open and the complete topologies.

| Comparison | Difference in E (novel viable per 1000 gate evaluations) | 97.5% bootstrap CI | Decision |
|---|---|---|---|
| E(C1) − E(C7) | −0.738 | [−0.754, −0.722] | C1 less economical |
| E(C1) − E(CC) | −2.308 | [−2.322, −2.295] | C1 less economical |

Both CIs exclude 0 on the wrong side. Under the decision rules, one refuted comparison is enough to refute the claim.

## Per-cell values (seeds 9210–9809)

| Cell | Cost per event (gate evaluations) | nvp/event | Viable/event | E (marginal) | Total nvp per 1000 evals |
|---|---|---|---|---|---|
| C1 canonical | 8.68 | 0.00398 | 0.516 | 0.300 | 0.459 |
| C2 flow alone | 0 | 0.00137 | 0.504 | — (baseline) | — |
| C5 shuffled | 9.10 | 0.00462 | 0.461 | 0.356 | 0.508 |
| C7 open | 13.59 | 0.01549 | 0.523 | 1.038 | 1.139 |
| CC complete | 30.00 | 0.07963 | 0.163 | 2.608 | 2.654 |

## Relation to the expectation

The expectation was written from register 2 (seeds 8690–8809): E(C1) 0.28, E(C7) 1.03, E(CC) 2.60. The fresh-seed values are 0.30, 1.04 and 2.61. The ordering and magnitudes replicate. The registration disclosed that the register 2 values had been seen, so this run tests the replication, and it replicates.

The shuffled topology (C5) is slightly more economical than canonical on both measures (E 0.356 vs 0.300; total efficiency 0.508 vs 0.459). That difference is descriptive only; it was not registered as a test and no CI is reported for it.

## What the result does and does not show

- **Shown:** under gate evaluations as the cost, the canonical sparse topology does not give more novel viable outputs per unit of processing work than the open or complete topologies. Complete gives about nine times as much processing-added novelty per unit cost as canonical.
- **Trade-off:** the complete topology's advantage is in novelty per cost, not viability. Its viable fraction is 0.163 against 0.516 for canonical. Register 1 showed the same trade-off. The economy claim, as registered, does not measure viability-weighted cost, and a viability-weighted cost measure would need its own registration.
- **Not measured:** energy. Gate evaluations are a proxy for processing work. They count the candidate checks made by the router. They are not energy, wall-clock time or memory. The register's economy claim was about this proxy, so the refutation is about gate evaluations. The question of energy is not answered here, and since the economy claim is refuted on the registered measure, no energy measure is pursued.
- **Limits:** the topologies are fixed (canonical, open, complete, shuffled), not cost-optimised designs. The marginal measure is defined against flow alone and only for novel viable outputs.

## Status of the four registers

1. Complete-graph control (register 1): complete beats open and canonical on novelty; viability falls. The sparse-constraint claim is out on this measure.
2. Topological mechanism (register 2): the shuffle's topological signature replicates; the association with novelty across seeds does not.
3. Rewiring sweep (register 3): the endpoint effect replicates; the response to rewiring is a step by β = 0.25, not a graded curve.
4. Cost (register 4, this document): the economy claim is refuted on gate-evaluation cost.

The four registers, taken in order, leave the sparse-canonical economy claim refuted, the shuffle effect replicated as a step, and the topological metrics not predicting it. The energy question remains open and unmeasured.
