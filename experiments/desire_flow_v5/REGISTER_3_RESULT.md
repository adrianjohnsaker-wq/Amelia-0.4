# Register 3 result: rewiring sweep, canonical to shuffled

Registration: `REGISTER_3_REWIRING.md` (sealed in `c700bef3`). Code: `flow9.py`, `run9.py`, `analyze_register3.py` (committed before the run). Data: `register3_8810-9209.jsonl` (400 seeds × 5 cells = 2000 rows, complete, no duplicates). Output: `register3_analysis_8810-9209.txt`.

## Registered results

| Test | Estimate | 97.5% bootstrap CI | Decision |
|---|---|---|---|
| Primary: mean slope of nvp on β | +0.000391 per unit β | [+0.000267, +0.000515] | **Supported** (slope > 0) |
| Secondary A: nvp(W100) − nvp(W00) | +0.000544 | [+0.000405, +0.000683] | **Supported** (endpoint > 0) |

Both are supported under the registered rules. Secondary A replicates the register 2 endpoint effect on fresh seeds (+0.00051 there, +0.00054 here).

## The shape is a step, not a graded curve

The primary is a linear slope across five cells. The descriptive means show that a linear reading misdescribes the path:

| β | nvp/event | viable/event | accepted swaps | canonical edges changed | Q | L | C | CYC |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.00403 | 0.517 | 0 | 0.000 | 0.190 | 2.108 | 0.443 | 27.0 |
| 0.25 | 0.00455 | 0.462 | 45.6 | 0.570 | 0.151 | 2.101 | 0.488 | 20.6 |
| 0.5 | 0.00459 | 0.456 | 92.6 | 0.588 | 0.148 | 2.088 | 0.489 | 20.6 |
| 0.75 | 0.00444 | 0.449 | 139.0 | 0.584 | 0.149 | 2.100 | 0.481 | 20.6 |
| 1 | 0.00457 | 0.462 | 185.4 | 0.583 | 0.148 | 2.090 | 0.488 | 20.7 |

- **Almost all of the change happens by β = 0.25.** At that point 57% of the canonical non-loop edges have already been rewired, and the topology metrics have reached their shuffled values (Q, CYC, C).
- **Novelty jumps at the first step and then stays flat.** From β = 0.25 to β = 1, nvp is 0.00455, 0.00459, 0.00444, 0.00457. Viability also falls at the first step (0.517 → 0.462) and then stays put.
- The positive primary slope is therefore carried mainly by the contrast between β = 0 and the rest. It does not show that novelty keeps rising with the amount of rewiring. The registered test is a linear slope and was not designed to distinguish a step from a gradient; the descriptive shape is the evidence that it is a step.

The "dose" in β is also not a fine-grained dose. Because the edge changes saturate early, the nominal β values do not map onto graded amounts of rewiring. A dose-response test that is sensitive to within-plateau change would need the attempt count to be spread differently, or edge-change fraction as the dose. That would be a new registration.

## What this supports and does not

- Supported: switching the topology from canonical to any substantially rewired (shuffled-type) form raises novelty per event, and lowers viability, on fresh seeds. This is the register 2 endpoint effect, now replicated.
- Not supported as a graded relation: that novelty increases in proportion to how far the topology is rewired. The response is close to a step between "canonical" and "rewired".
- The step itself is consistent with the earlier topological signature: the topology metrics change together at the first rewiring step, so the metrics cannot be separated along this path. Register 2 already found they do not predict the outcome across seeds.

## Limits

- One nested path per seed. Other paths between the two topologies are not tested.
- The descriptive means have no tests attached. The statement "flat from β = 0.25" is a reading of the means, not a registered result.
- Viability falls at the same step. Novelty per event is the registered outcome; the trade-off is noted, and the cost side is register 4.

## Next

Register 4 (cost). Its economy claim is still open, so it applies. It is registered and sealed before its run.
