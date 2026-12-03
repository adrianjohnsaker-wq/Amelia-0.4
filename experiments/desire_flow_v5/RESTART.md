# Restart: the test as stated, and what v5 already shows

Descriptive restatement. No new run, no new seeds, no new registration. Numbers come from the sealed confirmatory records (`confirmatory_8200-8249.jsonl`, seeds 8200–8249, n = 50) through `restart_measures.py`.

## The test

- **Desire** is a positive, productive flow. It is measured by what it produces: connection events and amalgamations, and how strongly they couple. It has no target and no reference to the Numogram.
- **Numogram** is processing. It takes the raw output of desire's flow and transforms it through its topology. It does not gate desire.
- **Question:** does Numogramic processing of desire's flow produce more novel, viable amalgamations per unit of flow than the same flow without processing?

Design: the six conditions C1–C6 and the diagnostic D1 in `REGISTRATION.md`. They are the same conditions as the restatement, with desire as the source and the Numogram as the processor.

## The three measures

| Measure | Definition | Value (confirmatory) |
|---|---|---|
| 1. Flow intensity | connection events per 10⁵ steps | 65 051 (desire, C1 = C2 = C5 = C6 by construction) |
| 2. Novelty per unit flow | novel viable amalgamations per event | C1 0.00400 · C2 0.00121 |
| 3. Processing effect | novelty per event, Full vs flow alone vs flow + shuffled vs flow + random | see below |

Paired by seed, 95% bootstrap CI:

| Contrast (novel viable per event) | Mean | 95% CI |
|---|---|---|
| C1 − C2: Full − flow alone | +0.00279 | [+0.00247, +0.00311] |
| C1 − C5: Full − flow + shuffled topology | −0.00031 | [−0.00073, +0.00012] |
| C1 − C6: Full − flow + random processing | +0.00017 | [−0.00023, +0.00059] |
| C5 − C6: shuffled − random | +0.00048 | [+0.00007, +0.00091] |

Per-event novelty by cell: C1 0.00400, C2 0.00121, C5 0.00431, C6 0.00383, D1 0.00427.

## What this answers

1. **Does processing add novelty to desire's flow?** Yes. Full processing produces about 3.3 times the novel viable amalgamations per event of flow alone, and the CI excludes zero.
2. **Is it the Numogram's topology, or any processing?** The data favour any processing. A shuffled topology of the same 29 gates does as well as the Numogram, and random processing does too. The Numogram-specific advantage is bounded above by about +0.00012 per event, or about 3% of the Full value. The shuffled topology may exceed Full by up to about 0.00073, or 18%.
3. **Desire alone.** Flow alone produces novel viable amalgamations (C2 > 0), so desire is productive without processing, at about 30% of the Full rate per event.

## Limits

- The viability criterion favours flow alone (`REGISTRATION.md`, §"v5 viability criterion"). So a processing gain against flow is a conservative test.
- The topology contrast (H2) was not resolvable at this precision (topology pilots, G-B failed). The bounds above say what the data exclude, not that the Numogram's structure is irrelevant at smaller effect sizes.
- Learned couplings W_p and the Numogram's learned tensors are part of the processing. The frozen-learning arm (D1) is 0.00427 per event, against 0.00400 with learning. This is within the CI of C1 − C5.
- This document does not carry over the walker mechanism, the activation feedback, κ, or the per-transition statistics from `experiments/desire_flow_part2` and `experiments/desire_flow_redesign`. Those tested the Numogram as a gate on desire's walk, which is not the test above. They are set aside, and their results are not evidence for it.

## Next step (needs your decision)

- **Accept** the processing result and report it as "processing through a sparse fixed gate set adds novelty to desire's flow", with the topology question open.
- **Resolve the topology question** with a registered test on new seeds, sized so the C1 − C5 CI excludes zero at a stated effect size. Its size needs to be set from the existing SD, as in the topology pilot.
