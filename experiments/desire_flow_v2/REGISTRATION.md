# Desire as positive flow, processed by the Numogram — Registration v2

## The test

**Does Numogramic processing of the positive flow of desire produce more novel, viable amalgamations than the same positive flow without that processing?**

- **Desire** is a positive productive force. It produces connections (couplings) and amalgamations. Its measure is its productivity. It has no target, no zone, and no reference to the Numogram.
- **The Numogram** is processing. It transforms what desire produces, through its topology, into novelty. It does not gate whether desire acts.

## Disclosure and history

- **v1** (`../desire_flow_v1/REGISTRATION.md`, `REPORT.md`) did not test this question. Its desire emission rate depended on zone affinity, so the Numogram gated desire. The v1 results are not evidence on this test and should not be cited as such.
- **Design-phase pilot.** Before this registration was sealed, a pilot was run on seeds 9100–9119 while the design was being corrected. It showed G2 failing, with the topology not changing novelty relative to a shuffled topology. Those seeds are now used up for inference. The sealed pilot below uses fresh seeds.

## Repository grounding

- `numogram_engine_compact_core.py` — pinned copy at `../desire_flow_v1/`, SHA-256 `000b70d8…61ec`, byte-identical to commit `60bc57df`. Only the transition function `_transition_probs` and the syzygy matrix `S` are used.
- `becoming_trajectory_engine.py` — the interpretation of novelty as creative surge (context only, not used in the computation).

## Constructs

**Desire (positive flow).** Intensity `I`. Each step, an event occurs with probability `σ(b0 + b1·I)`. On an event:
1. Desire draws a raw amalgamation: a K-walk over its own coupling graph `W`, each next symbol proportional to `W[s][·] + ε`.
2. Desire couples one pair, proportional to `W + ε`: `W[a][b] += 1`.
3. `I ← (1 − λ)·I + γ`.

Desire's random stream is identical across processing conditions, so its flow, its events, and the coupling graph `W` are identical across them. Processing changes content only.

**Processing (the Numogram).** Applied to the raw amalgamation. The output starts at the raw amalgamation's first symbol. Each next symbol `j` from `cur` is drawn with weight `kernel[cur][j] · (W[cur][j] + ε)`:
- `numogram`: `kernel` is the engine's own transition function over `S`.
- `shuffled`: as `numogram`, with the off-diagonal weights of `S` permuted (symmetry and diagonal kept).
- `random`: as `numogram`, with `kernel` replaced by a fixed random matrix (entries uniform(0,1), drawn once per run). The same coupling structure, with no Numogram topology.
- `none` (flow alone): the output is the raw amalgamation.

**Viability (flow-internal, option 1).** An amalgamation is viable if every adjacent pair `a → b` has `W[a][b] > 0` at the time it is produced. The reference is desire's own coupling graph, not the Numogram. Processing that ignores desire's couplings is penalised. Processing that routes through them is not.

**Novel.** The output tuple has not been produced earlier in the run.

**Output.** Novel viable amalgamations.

Parameters fixed here: `T = 20 000`, `K = 4`, `ε = 0.05`, `b0 = −1.0`, `b1 = 0.1`, `λ = 0.02`, `γ = 0.5`. Code: `flow2.py` (SHA-256 recorded in `SEAL.txt`).

## Conditions

| Condition | Desire | Processing | Tests |
|---|---|---|---|
| Full | on | numogram | The hypothesis |
| Flow alone | on | none | What positive desire produces by itself |
| Flow + shuffled topology | on | shuffled | Whether it is the Numogram's topology or any processing |
| Flow + random processing | on | random | Whether it is processing at all, or more attempts |
| Numogram alone | off | numogram | Reported as zero by construction: processing needs a flow to act on |
| Both off | off | none | Reported as zero by construction |

Desire-off conditions produce no events, so they yield zero outputs by definition. They are reported, not tested.

## Measurements

1. **Flow intensity:** events per 1 000 steps. Identical across processing conditions by construction.
2. **Novelty per unit flow:** novel amalgamations per event.
3. **Processing effect:** novel viable amalgamations per event, Full versus the comparison conditions.

## Seeds

- **Pilot (gates): 9120–9139.** Fresh. Not used before this registration.
- **Confirmatory: 8200–8299** (100 seeds, 800 runs). Not used before this registration. Seeds 8000–8099 were used by v1.

## Gates (pilot seeds 9120–9139)

The confirmatory run goes ahead only if all five gates pass. If any fails, the confirmatory run is not performed, the failure is reported, and the design returns to the operator. **No change to the design is made to pass a gate.**

- **G1 — processing changes viability:** viable per event, Full minus flow alone, has a 95% CI that excludes 0.
- **G2 — topology changes novelty:** novel per event, Full minus shuffled, has a 95% CI that excludes 0.
- **G3 — viability is informative:** mean viable fraction for flow alone and for Full both lie strictly between 0.05 and 0.95.
- **G4 — outputs are non-degenerate:** minimum distinct outputs across Full runs is at least 50.
- **G5 — flow is non-degenerate:** minimum events across flow-alone runs is at least 1 000.

## Hypotheses (paired by seed; bootstrap 95% CI over seeds, 10 000 resamples; sign-flip permutation p; Holm across H1–H5)

| ID | Contrast | Predicted | Role |
|---|---|---|---|
| **H1** | novel-viable per event: Full − flow alone | > 0 | **Primary.** Processing adds novel viable amalgamations to the flow. |
| H2 | novel-viable per event: Full − shuffled | > 0 | Specificity of the Numogram's topology. |
| H3 | novel-viable per event: Full − random | > 0 | Beyond processing in general. |
| H4 | novel per event: Full − flow alone | > 0 | Novelty specifically. |
| H5 | viable per event: Full − flow alone | ≠ 0, two-sided | The viability cost or gain of processing. |

A hypothesis is **supported** only if its CI excludes 0 in the predicted direction after Holm correction. A significant result in the reverse direction is reported as **reversed**. Otherwise it is **not supported**. No hypothesis is redefined after the run.

## What would count as a negative result

- H1 not supported: processing does not add novel viable amalgamations to the flow.
- H2 or H3 not supported: the topology does not beat a shuffled topology or random processing.
- H1 reversed: processing reduces novel viable output.
- H4 not supported but H5 positive: processing makes outputs viable but not novel.

Each is an acceptable result.

## Limits (stated before running)

1. **Viability is flow-internal, by choice (option 1).** Viable outputs follow desire's couplings. That favours processing that routes through the flow and penalises processing that ignores it. The choice is registered, not derived from the repository, which contains no viability criterion.
2. **Positive feedback concentrates the coupling graph.** Desire's couplings reinforce themselves, so outputs collapse to a few hundred distinct amalgamations per run. Novelty may be limited by this collapse rather than by processing. The collapse is measured as a diagnostic, not controlled.
3. **Desire is a model.** Intensity and coupling are a design choice. The repository does not define desire as a flow, and the registration does not claim validation.
4. **Processing is one implementation** of "processing through topology": a reweighting of desire's walk by the kernel. Other implementations were not tested.
5. **One parameter set,** fixed above. Sensitivity was not tested.
6. **The Numogram-alone and both-off conditions are zero by construction.** They are reported to show what processing does without a flow, and they are not part of the hypothesis tests.

## Seal

This file and `flow2.py`, `run2.py`, `analyze2.py` are committed before the sealed pilot is run on seeds 9120–9139. The pilot is then checked against the gates, and the confirmatory run on 8200–8299 follows only if all gates pass. Commit hashes and outcomes are recorded in `REPORT.md`.
