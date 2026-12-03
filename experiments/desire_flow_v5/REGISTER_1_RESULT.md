# Register 1 result: complete-graph control, seeds 8570–8689

Registered in `REGISTER_1_COMPLETE_GRAPH.md` (commit `a4e6a9c0`, sealed before the run). Data: `register1_8570-8689.jsonl` (120 seeds × 5 cells). Analysis: `analyze_register1.py`, output `register1_analysis.txt`.

## Primary (H1): complete − open, exact novel viable per event

| Contrast | Mean | 95% CI | Verdict |
|---|---|---|---|
| CC − C7 (complete − open) | +0.06369 | [+0.06290, +0.06450] | SUPPORTED: complete beats open |
| CC − C1 (complete − orange, secondary) | +0.07554 | [+0.07481, +0.07628] | SUPPORTED |

Under the registered rule, the sparse-constraint claim is out: novelty on the registered measure keeps rising past the open level.

## Descriptive: the cost is viability

| Cell | Edges | Novel viable / event | Viable / event | Distinct outputs | Gate evaluations per routed step |
|---|---|---|---|---|---|
| C1 Orange | 29 | 0.00397 | 0.518 | 288 | 2.89 |
| C2 Flow alone | — | 0.00139 | 0.497 | 517 | — |
| C5 Shuffled | 29 | 0.00452 | 0.449 | 280 | 3.03 |
| C7 Open | 50 | 0.01582 | 0.527 | 1 338 | 4.53 |
| CC Complete | 100 | 0.07950 | **0.163** | 7 218 | 10.00 |

- Viability is flat from orange to open (0.52–0.53) and falls sharply at complete (0.16).
- Distinct outputs rise from 1 338 (open) to 7 218 (complete), and novel viable output rises with them. Most of the new outputs are not viable under the v5 criterion, which is set by desire's own coupling graph.
- The shuffled topology's viability is lower than orange's (0.449 against 0.518), so the registered C5 advantage in the earlier test came with a viability cost too.

## What this changes

1. **The sparse-constraint claim is out**, on the registered measure, and the earlier claim "viability is flat across levels" holds only up to the open topology.
2. **The registered measure rewards volume.** Novel viable per event is novel × viable. At complete the viable fraction collapses, but the count of distinct outputs is so large that the product still rises. A reader can read "novelty" and "viability" as separate axes only if both are reported.
3. **Novelty and viability trade off** once fan-out passes the open level. The peak of viable novelty may lie between open and complete, which the ladder does not resolve.

## What this does not establish

- That complete-graph outputs are creatively better. They are more numerous and less often viable; quality is not measured.
- Anything about the shuffled topology's mechanism. That is register 2.
