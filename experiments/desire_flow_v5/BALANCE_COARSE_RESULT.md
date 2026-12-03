# Result: intermediate balance (test 1) and coarse novelty (test 2), seeds 8450–8569

Registered in `TESTS_BALANCE_AND_COARSE.md` (commit `cb104de3`, sealed before the run). Data: `balance_coarse_8450-8569.jsonl` (120 seeds × 4 cells). Analysis: `analyze_balance_coarse.py`, output `balance_coarse_analysis.txt`. Verdicts as registered.

## Test 1: intermediate balance (exact novelty, per event)

| Contrast | Mean | 95% CI | Verdict |
|---|---|---|---|
| A1: intermediate L10 − orange | +0.00430 | [+0.00402, +0.00460] | **SUPPORTED** |
| A2: intermediate L10 − open | −0.00756 | [−0.00800, −0.00710] | **REVERSED** |

The intermediate level beats orange, but the open topology beats it. Across the ladder, novel viable per event rises monotonically with fan-out:

| Cell | Edges | Exact novel viable / event | Viable / event | Distinct outputs |
|---|---|---|---|---|
| C1 Orange | 29 | 0.00421 | 0.525 | 288 |
| L10 | 39 | 0.00851 | 0.548 | 653 |
| L19 | 48 | 0.01436 | 0.520 | 1 258 |
| C7 Open | 50 | 0.01607 | 0.523 | 1 338 |

**Reading:** no interior balance point appears on this ladder. Novelty increases with openness at every step. The "balance" hypothesis, that an intermediate level beats both extremes, is not supported; the open extreme is the best level tested.

## Test 2: coarser novelty definitions (open − orange, per event)

| Measure | Orange | Open | Difference | 95% CI | Verdict |
|---|---|---|---|---|---|
| Exact tuple (reference) | 0.00421 | 0.01607 | +0.01186 | [+0.01141, +0.01231] | — |
| B1 zone-set (primary) | 0.00103 | 0.00192 | +0.00089 | [+0.00080, +0.00098] | **ROBUST** (as registered) |
| B2 gate-set (secondary) | 0.00352 | 0.01406 | +0.01055 | [+0.01015, +0.01093] | **ROBUST** |

**Reading, with a caveat on the rule.** The registered verdict is robust, because the zone-set CI lies entirely above the +0.0004 threshold. But the rule is absolute, and in relative terms the gain is cut substantially:

- Exact novelty: open is about 3.8× orange.
- Zone-set novelty (primary): about 1.9× orange.
- Gate-set novelty: about 4.0× orange; coarsening to gates keeps almost all of the gain.

So most of the exact gain is in the ordering of zones, but not all of it. Gate-level novelty keeps the gain, which means the open topology produces new gate combinations, not only reorderings of the same zones. The zone-set measure is the coarsest and shows the smallest relative gain.

The registered rule would have called a shrinking gain "robust" even at a 60% cut. I'm recording that as a limit of the rule. It is not being changed after the result.

## What this supports

- Novelty increases monotonically with fan-out along the tested ladder. No balance point below the open extreme was found.
- The open topology's gain survives both coarser definitions in absolute terms, and survives strongly at the gate level. At the zone level its relative size roughly halves.
- Viability is flat across levels (0.52–0.55), so the gain is not paid for in viability.

## What this does not support

- An optimal balance. The ladder's order is fixed and disclosed; another order could give other intermediate levels.
- That the outputs are creatively interesting. Novelty here is a count of new combinations under each definition. Creative interest is still a judgement, not measured.
