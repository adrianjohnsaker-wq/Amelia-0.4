# Desire as positive flow; the Numogram creates couplings — Registration v3

## The test

**Does Numogramic processing, by creating couplings, produce more novel, viable amalgamations from desire's positive flow than the same flow without that processing?**

This is a different claim from v2. In v2, processing reweighted desire's existing couplings. Here, processing creates couplings. It can open paths that desire has not produced, and those paths feed back into desire's future walks.

- **Desire** is a positive productive force. Its measure is productivity: events, couplings, amalgamations. It has no target, zone, or reference to the Numogram.
- **The Numogram** processes desire's output and writes the transitions it routes as couplings. It does not gate desire's events.

## Disclosure and history

- **v1** did not test this question. Its desire emission depended on zone affinity, so the Numogram gated desire. Superseded.
- **v2** (`../desire_flow_v2/`) is closed as a null under its own model. Processing reweighted desire's couplings, so it could not reach new paths. v3 is a new claim, not a revival of v2.
- **Smoke test.** Before sealing, the simulation was run once on seed 9140 for debugging. That seed is excluded from the pilot below. The smoke test showed a large processing effect and no topology specificity (see limits). It is not evidence for or against any hypothesis.

## Repository grounding

- `numogram_engine_compact_core.py` — pinned copy at `../desire_flow_v1/`, SHA-256 `000b70d8…61ec`, byte-identical to commit `60bc57df`. Only `_transition_probs` and the syzygy matrix `S` are used.

## Constructs

**Desire (positive flow).** Intensity `I`. Each step an event occurs with probability `σ(b0 + b1·I)`. On an event:
1. A raw amalgamation: a K-walk over the total coupling graph `W_t = W_d + W_p`, next symbol proportional to `W_t[s][·] + ε`.
2. Desire endorses one pair, proportional to `W_t + ε`: `W_d[a][b] += 1`.
3. `I ← (1 − λ)·I + γ`.

Event timing and intensity depend only on desire's stream. They are identical across processing conditions. Processing changes the content of outputs and, through `W_p`, the future coupling graph that desire walks.

**Processing (the Numogram creates couplings).** The output starts at the raw amalgamation's first symbol. Each next symbol is drawn from the processing kernel alone, with no weighting by desire's couplings. Every routed transition `a → b` is written as a Numogram coupling: `W_p[a][b] += κ`.
- `numogram`: kernel = the engine's `_transition_probs` over `S`.
- `shuffled`: as `numogram`, with the off-diagonal weights of `S` permuted (symmetry kept).
- `random`: kernel = a fixed random matrix (uniform(0,1) entries, drawn once per run). Same creation mechanism, no Numogram topology.
- `none` (flow alone): output = raw amalgamation. `W_p` stays empty.

**Viability (revisited).** An output is viable if every adjacent pair `a → b` has `W_d[a][b] > 0`, i.e. desire has endorsed it. Numogram-created couplings count as viable only after desire endorses them. Processing alone can never make an output viable.

**Novel.** The output tuple has not been produced earlier in the run. **Output:** novel viable amalgamations.

Parameters fixed here: `T = 20 000`, `K = 4`, `ε = 0.05`, `b0 = −1.0`, `b1 = 0.1`, `λ = 0.02`, `γ = 0.5`, `κ = 1.0`. Code: `flow3.py`, `run3.py`, `analyze3.py` (hashes in `SEAL.txt`).

## Conditions

| Condition | Desire | Processing | Tests |
|---|---|---|---|
| Full | on | numogram | The hypothesis |
| Flow alone | on | none | What positive desire produces by itself |
| Flow + shuffled topology | on | shuffled | Whether it is the Numogram's topology or any processing |
| Flow + random processing | on | random | Whether it is processing at all |
| Numogram alone | off | numogram | Zero by construction: processing needs a flow |
| Both off | off | none | Zero by construction |

## Measurements

1. **Flow intensity:** events per 1 000 steps. Identical across processing conditions by construction.
2. **Novelty per unit flow:** novel amalgamations per event.
3. **Processing effect:** novel viable amalgamations per event, Full against the comparison conditions.
4. **Diagnostics (not hypotheses):** Numogram-created edges, desire-endorsed edges, and the fraction of routed transitions that desire had endorsed at the time they were routed.

## Seeds

- **Pilot (gates): 9141–9160.** Not used before this registration except seed 9140, which was run once in a debugging smoke test and is excluded.
- **Confirmatory: 8300–8399** (100 seeds, 800 runs). Not used before this registration.

## Gates (pilot seeds 9141–9160)

The confirmatory run goes ahead only if all five gates pass. If any fails, the confirmatory run is not performed, the failure is reported, and the design returns to the operator. **No change to the design is made to pass a gate.**

- **G1 — processing changes viability:** viable per event, Full minus flow alone, has a 95% CI excluding 0.
- **G2 — topology changes novelty:** novel per event, Full minus shuffled, has a 95% CI excluding 0. Either direction satisfies the gate, since the gate tests whether the instrument can detect a topology difference.
- **G3 — viability is informative:** mean viable fraction for flow alone and for Full both lie strictly between 0.05 and 0.95.
- **G4 — outputs are non-degenerate:** minimum distinct outputs across Full runs is at least 50.
- **G5 — flow is non-degenerate:** minimum events across flow-alone runs is at least 1 000.

## Hypotheses (paired by seed; bootstrap 95% CI over seeds, 10 000 resamples; sign-flip permutation p; Holm across H1–H5)

| ID | Contrast | Predicted | Role |
|---|---|---|---|
| **H1** | novel viable per event: Full − flow alone | > 0 | **Primary.** Processing that creates couplings adds novel viable amalgamations to the flow. |
| H2 | novel viable per event: Full − shuffled | > 0 | Specificity of the Numogram's topology. |
| H3 | novel viable per event: Full − random | > 0 | Beyond processing in general. |
| H4 | novel per event: Full − flow alone | > 0 | Novelty specifically. |
| H5 | viable per event: Full − flow alone | ≠ 0, two-sided | The viability cost or gain of processing. |

A hypothesis is **supported** only if its CI excludes 0 in the predicted direction after Holm correction. A significant result in the reverse direction is reported as **reversed**. Otherwise **not supported**. No hypothesis is redefined after the run.

## What would count as a negative result

- H1 not supported: processing that creates couplings does not add novel viable amalgamations.
- H2 or H3 not supported: the Numogram's topology does not beat a shuffled topology, or processing in general.
- H1 reversed: processing reduces novel viable output.
- A significant H4 but not H2: novelty comes from processing in general, not the topology.

Each is an acceptable result.

## Limits (stated before the pilot)

1. **Dense kernel saturates the coupling graph.** The Numogram's kernel is a softmax over all ten zones, so routing through it writes couplings across all 100 pairs within a few hundred events. The random kernel does the same. Once saturated, the topology cannot matter, and H2 and H3 will likely be uninformative. This is predicted from the smoke test and is not a finding. The gates are the test of whether it holds.
2. **Viability is revisited but still a choice.** It is desire's endorsement, which means processing-created paths are viable only once desire has walked them. The choice is registered, not derived from the repository.
3. **Processing now feeds desire.** Through `W_t`, processing changes which couplings desire walks. Event timing and intensity are not affected. This is the intended claim, but it means raw amalgamations differ across processing conditions.
4. **Desire is a model.** The repository does not define desire as a coupling flow. The registration does not claim validation.
5. **One parameter set,** fixed above. Sensitivity was not tested.
6. **Numogram alone and both-off are zero by construction** and are reported, not tested.

## Seal

This file, `flow3.py`, `run3.py`, and `analyze3.py` are committed before the sealed pilot runs on seeds 9141–9160. The pilot is checked against the gates. The confirmatory run on 8300–8399 goes ahead only if all five pass. Outcomes go in `REPORT.md`.
