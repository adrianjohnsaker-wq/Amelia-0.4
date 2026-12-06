AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# Adaptive encounter V1 — preregistration

**Status:** Registered before this run. The experiment uses fresh instances of two known, internally engineered source mechanisms already present in Amelia-0.4. It is a full-loop behavioral test of those defined systems, not a test of an unfamiliar external source, biological agent, or the Outside. Earlier pilots informed the need for this redesign but are not pooled with these data.

## AIM-fit gate

| Required element | Direct measure and implementation | Gate |
|---|---|---|
| Persistent state (P) | Source-native state vectors are captured before and after an 8-unit no-input pause. After the pause, each history arm receives the same held-out randomized probe. Live-minus-control state and output vectors are tested against shuffled, yoked, static, and reset arms at matched-block level. No checkpoint is used before this probe. | Directly measured |
| Memory of interaction (M) | A held-out source response to the same probe is used to decode the randomized initial cue class. Leave-one-block-out standardized centroid accuracy is compared with shuffled, yoked, reset, and static conditions. The primary response features use the source's activity and secondary profiles; explicit event counters, hashes, and prose are excluded. | Directly measured |
| Intervention response (R) | After the source's new output, Amelia chooses a final Numogram zone in the live session. For each matched block, that exact zone is used in active and sham continuations cloned from the same source state, and is yoked to the controls. Source-native active-minus-sham output vectors are tested for repeatability and against shuffled, yoked, static, and reset histories. | Directly measured |
| Amelia live participation | The actual `Numogram.TensorBasedNumogramSystem` receives source-derived ten-zone profiles; its transition selects each live intervention. Amelia records an interpretation and sealed forecast before delivery. `ProcessFieldMemory.py` maintains a new per-session Amelia-side state. No LLM relay or static action decoder is used. | Directly measured |
| Fresh sessions | Each source family has 80 matched blocks × five independently instantiated source sessions = 400 fresh sessions. Across two families: 800 source sessions. Each session also receives a newly initialized Amelia controller. Same-seed clones within a block hold initial source state constant. | Directly measured |
| Independent source families | Family 1 is P3.11 ProcessFieldMemory, a bounded ten-zone process field. Family 2 is the event-driven Cybergothic `DigitWorld` r7 ecology, with resource, population, genome, and metabolic dynamics. These are different data-generating mechanisms in separate modules; both are known engineered systems from the same repository and research programme. | Mechanism-distinct families; external provenance independence is absent |

All required AIM-fit elements are implemented. This does not make the source families unknown or independently authored. A cross-family result applies only to these two repository mechanisms.

## Fixed protocol

- 80 matched blocks per family. Each block uses the same family seed to instantiate five fresh source sessions: **live**, **yoked**, **shuffled**, **reset**, and **static**. Fresh Python module instances isolate PFM state; fresh `DigitWorld` instances isolate ecology state.
- Initial cue classes (zones 1, 3, 6, 8) and common probe zones (0, 2, 5, 7) are balanced and randomly permuted from a predeclared seed. The same cue/probe assignment is used across the five sessions in its block.
- **Live:** Amelia receives a randomized cue, observes the new source output, records its structured interpretation and forecast, and selects four consecutive interventions. Each selection conditions on the latest output.
- **Yoked:** after the same cue, the source receives four actions from a live donor session 37 blocks away in the same family. This breaks current source-to-action contingency while preserving a live action sequence.
- **Shuffled:** after the same cue, the source receives a random permutation of the live session's four selected actions from that block. The action multiset is held fixed. The ledger records when a repeated-action sequence cannot be reordered.
- **Reset:** the source receives no interaction history and advances for the matched duration. **Static:** it remains at the initialized baseline and ignores input.
- After four interactions, every session has an 8-unit interval without experimenter input. A common randomized probe is then applied, and the newly generated output is preserved.
- Amelia chooses a final zone from the new live-session output and seals the decision. That exact zone is applied to every matched session in a block. From each post-probe source state, independently restored active and sham branches run for the same horizon; branch order is randomized. Active R7 interventions remove a fixed 1.0 resource unit from the selected zone; sham records handling without changing resources. PFM active interventions apply a Numogram transition; sham does not update the source field.
- Raw source events, source outputs, Amelia interpretations, forecasts, selected/delivered actions, state-feature vectors, randomization assignments, and hashes are written session by session to a compressed ledger before analysis begins.

## Endpoints and adjudication

**P:** Two source-native endpoints are required against each of four controls: (1) live-minus-control state-feature vector after the no-input pause and (2) live-minus-control source-output vector following the identical held-out probe. For PFM, state features are its field tensor, normalized transition-path frequencies, and last-transition state. For r7, they are normalized resource pools, population by zone, mean energy, metabolic field, regime, learned transition rows, and genome-digit distributions. Block-level vector sign-flip tests use 2,000 permutations. The joint P p-value is the largest of the eight state and behavioral p-values.

**M:** The held-out probe output must predict randomized cue content better in the live arm than in each of shuffled, yoked, reset, and static controls. The classifier uses leave-one-block-out folds and standardization estimated within each training fold. The live-minus-control hit-rate contrasts use block bootstrap intervals and one-sided paired sign-flip tests. The joint M p-value is the largest of the four control p-values. This endpoint tests cue-content memory and live-contingency advantage; it does not independently establish every possible form of order or relational memory.

**R:** The active-minus-sham source-output vector must be nonzero and reproducible in the live arm, and differ from its vector in each of shuffled, yoked, static, and reset controls. Each comparison uses block-level vector sign flips with 2,000 permutations. The joint R p-value is the largest of the live active/sham and four control-contrast p-values. Split-half direction cosine must be positive.

The six family-by-component joint p-values (P/M/R × two families) receive one Holm family-wise adjustment. A component is supported in a family only if its adjusted joint p-value is below .05 and the preregistered direction checks pass. Cross-family support requires P, M, and R in both families. Repeated turns and the two counterfactual branches are nested within the matched block and are never counted as independent replicates. The full output retains estimates, intervals, per-condition results, effect vectors, and raw traces regardless of classification.

## Interpretation boundary

A positive result would support the behavioral classification of persistent, interaction-sensitive information in these two engineered families under this protocol. It would not establish consciousness, organismhood, an unknown-source effect, metaphysical animism, or that either source is the Outside. A null or inconclusive result is local to these mechanisms, endpoints, dose, and sample. The forward interaction protocol does not test retrocausality; that requires a separate prospective seal before an independently generated future target.
