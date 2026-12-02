# Desire as creative flow, enhanced by Numogram processing — Registration v1

## Central aim

Desire and the Numogram together provide better creative output, connections, and amalgamations.

Stated as the test: **desire as a positive creative flow, enhanced by Numogram processing, produces more originality per unit time than either desire or the Numogram alone, and than neither.**

## Disclosure and scope

This registration replaces the NDAX-1 operationalisation as the basis for this aim. The NDAX-1 results are unchanged and are not rebutted by this registration. NDAX-1 proxied desire as a preference for busy parents and let the Numogram modulate acceptance only. This registration gives desire a feedback flow and lets the Numogram shape what is produced.

Repository grounding (commit `60bc57df`):
- `numogram_engine_compact_core.py` (pinned copy here, SHA-256 `000b70d8…61ec`, byte-identical to the commit). The zone transition function `_transition_probs`, the syzygy matrix `S`, and the zone-dependent desire affinity `0.4 + 0.05·zone` (`profile()`, key `desire`).
- `becoming_trajectory_engine.py`: "creative surge — deterritorialization through novelty". This is the interpretation that links novelty to flow.

The repository contains no formal definition of desire as creative flow. The mapping below is a design choice. It is registered here, before any run, so it can be checked.

## Constructs and their operationalisation

| Construct | Operationalisation | Grounding |
|---|---|---|
| Numogram processing | Zone transitions from the engine's kernel (`_transition_probs`, syzygy `S`). | `numogram_engine_compact_core.py` |
| No-Numogram control | Uniform zone transitions over 10 zones. | Replaces the kernel only. |
| Structure-destroyed control | Engine kernel with the off-diagonal weights of `S` permuted (symmetry, diagonal and multiset kept). | Tests whether the specific syzygy structure matters. |
| Desire affinity | Zone affinity `0.4 + 0.05·zone`. | `profile()["module_affinity"]["desire"]` |
| Desire as flow | Emission probability `σ(b0 + b1·F + b2·(affinity − 0.6))`, with flow `F ← (1−λ)·F + γ·creative`. | `becoming_trajectory_engine.py` ("creative surge") |
| Desire off | Emission probability `σ(b0)`, constant. `F` unused. | |
| Creative concept | An emitted concept (the last K = 4 zone states) that is **novel** in this run and **coherent**. | See below. |
| Coherence | Log-probability of the concept under the reference grammar (the unshuffled engine kernel) is at or above the median over all 10⁴ sequences. | Fixed before running. |
| Originality yield | Creative concepts per emission, over the first E = 4 000 emissions. | Matched count. |
| Creative output rate | Creative concepts per 1 000 steps, over T = 20 000 steps. | The aim's combined measure. |
| Flow | Emissions per 1 000 steps. | Manipulation check for desire. |

Parameters fixed here: T = 20 000; E = 4 000; K = 4; b0 = 0.0; b1 = 0.5; b2 = 4.0; λ = 0.01; γ = 0.2; initial zone 7. Code: `flow.py`, SHA-256 `4904871d…2322`.

## Design

Six cells: desire ∈ {off, on} × mode ∈ {engine, uniform, shuffled}.

- **Confirmatory seeds: 8000–8099** (100 per cell, 600 runs). Not used in the repository before this registration (checked).
- **Pilot seeds: 9000–9019.** Instrument checks only (gates below). Not for inference.

The random number streams are seeded by seed and are independent of the cell.

## Primary and secondary quantities

- **Primary output:** creative output rate, per cell and seed.
- **Primary originality:** originality yield (matched E).
- **Flow:** emissions per 1 000 steps.
- **Diagnostic only:** novel-only yield and novel rate. Novelty without coherence is reported but is not the outcome. The uniform control maximises novelty by construction.

## Hypotheses (paired by seed; bootstrap 95% CIs over seeds, 10 000 resamples)

| ID | Contrast | Predicted direction | Role |
|---|---|---|---|
| **A** | creative rate (on, engine) − creative rate (off, uniform) | > 0 | The aim: desire plus Numogram versus neither. |
| **B** | creative rate (on, engine) − creative rate (off, engine) | > 0 | Desire's effect, given the Numogram. |
| **C** | creative rate (on, engine) − creative rate (on, uniform) | > 0 | The Numogram's effect, given desire. |
| **D** | yield (on, engine) − yield (on, uniform) | > 0 | Originality: the Numogram's effect per emission, given desire. |
| **E** | creative rate (on, engine) − creative rate (on, shuffled) | > 0 | Specificity of the syzygy structure. |
| **F** | [creative rate (on, engine) − (on, uniform)] − [creative rate (off, engine) − (off, uniform)] | ≠ 0 | Interaction: is the Numogram's contribution larger when desire is on? Two-sided. |

Holm correction across A–F. A hypothesis is **supported** only if its CI excludes 0 in the predicted direction after correction. Otherwise it is **not supported**. A significant result in the reversed direction is reported as reversed. No hypothesis is redefined after the run.

Expected by construction, reported as a manipulation check and not as support: flow (emission rate) is higher with desire on, because the flow gain depends on creative output.

## Instrument gates (pilot seeds 9000–9019)

The confirmatory run goes ahead only if all five gates pass. If any fails, the confirmatory run is not performed, the failure is reported, and the design returns to the operator.

- **G1 — Numogram bites on yield:** yield(engine) − yield(uniform), with desire on, has a CI that excludes 0.
- **G2 — Desire bites on flow:** emission rate (on) − (off), with the engine, has a CI that excludes 0.
- **G3 — Structure control differs:** yield(engine) − yield(shuffled), with desire on, has a CI that excludes 0.
- **G4 — No saturation:** the number of distinct concepts is below 9 000 in every pilot run (the space is 10⁴).
- **G5 — Matched count reached:** every confirmatory run has at least E = 4 000 emissions. Any run that does not is excluded and counted in the report.

## What would count as a negative result

- Hypothesis A not supported: desire plus the Numogram does not beat neither.
- Hypothesis C or D not supported: the Numogram does not add originality, given desire.
- Hypothesis F not supported: the Numogram's contribution does not depend on desire.
- A reversal of C or D: the Numogram reduces creative output.

Any of these is an acceptable result. The design was not built to favour the aim.

## Limits (stated before running)

1. **Circular coherence.** The coherence reference is the Numogram's own kernel. Numogram-generated concepts are coherent by construction, so a yield advantage on coherence partly reflects that construction. This design cannot establish coherence external to the Numogram. The only external test would be against data outside this repository.
2. **Output is a zone trajectory,** not a semantic product. No external validity is claimed.
3. **Desire-as-flow is a model.** The repository does not specify it. The mapping is a design choice, registered here for checking, and the registration does not claim it is validated.
4. **One parameter set.** The parameters are fixed above. Sensitivity is not tested in this registration.
5. **The uniform control is the only no-Numogram comparison.** A structured non-Numogram control is not included.

## Seal

This file and `flow.py` are committed before the pilot is run. The pilot is run after this commit, then the gates are checked, then the confirmatory run is performed on 8000–8099. Commit hashes are recorded in `REPORT.md`.
