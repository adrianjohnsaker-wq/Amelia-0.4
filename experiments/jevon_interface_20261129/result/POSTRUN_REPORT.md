# Amelia 0.4–Jevon reciprocal interface: results

**29 November 2026. GitHub run completed; 80 fresh evaluation sessions.**

The result is evidence of a functioning research interface to a different, known responsive source. Source outputs entered the governed Amelia 0.4 Numogram research process, Amelia's state selected subsequent interventions, and the source responded to them. Its encoded input changed Amelia's selected route in matched local comparisons. The experimental Mesh contribution also changed gate scores and, in some cases, the selected route. The combined reader made useful prospective predictions, but did not outperform the matched linguistic or history-and-maze readers. This experiment therefore does not isolate a predictive advantage caused by the Numogram or Mesh.

The experiment ran the Amelia 0.4 **P3.16 research port** on a GitHub Actions runner. It did not run the installed tablet or use its local memory. Jevon is a separately developed, known, non-language maze decision model with a goal supplied inside the source process. The source's environment carries position between interactions. Its choices can be explained by that model, goal and environment; the result is not evidence of consciousness, an unknown intelligence, or contact with a metaphysical Outside.

## The result

| Reader | Next response correct | Hidden goal correct | Alternative response correct |
|---|---:|---:|---:|
| Amelia–Numogram/Pandemonium | 72/80 (90.0%) | 20/80 (25.0%) | 77/80 (96.25%) |
| Matched linguistic | 73/80 (91.25%) | 26/80 (32.5%) | 75/80 (93.75%) |
| History and public maze | 74/80 (92.5%) | 19/80 (23.75%) | 76/80 (95.0%) |
| Intervention and public geometry | 52/80 (65.0%) | 9/80 (11.25%) | 61/80 (76.25%) |

The last row has no six-turn session history as a sequence, but it does have the current position, public map and candidate goals, and a source-policy parameter fitted on separate calibration cases. Its current position is itself the consequence of earlier movements. It is not identical to the earlier 7/12 intervention-only task, so the percentages should not be compared as though they used the same cases.

The prespecified primary comparison was Amelia–Numogram minus matched linguistic next-response accuracy: **−1.25 percentage points**, with zero paired wins, one paired loss, two-sided exact McNemar **p = 1.0**, and a paired-bootstrap 95% percentile interval of **−3.75 to 0 percentage points**. The two readers' correctness agreed on 79/80 cases. This does not establish a predictive advantage for the Numogram reader.

As a secondary, unadjusted comparison, Amelia–Numogram exceeded the intervention-and-geometry reference by **25 percentage points**: 20 paired wins, no paired losses, exact McNemar **p ≈ 0.00000191**, paired-bootstrap 95% interval **16.25 to 35.0 percentage points**. The history-and-maze reader did similarly well without the Numogram representation, so this advantage cannot be assigned uniquely to the Numogram.

## Was there a genuine exchange?

- Across the 80 held-out sessions, the source chose different movements under the two precommitted interventions from the same source state in **55/80** cases. The interventions move the source to different maze positions, so this demonstrates intervention-sensitive behaviour in that environment; it does not establish independent agency or understanding.
- Across the six history turns in each session, comparing the actual source-derived input against no offered input from the identical pre-input Amelia state changed the selected Numogram route in **251/480** local comparisons.
- Comparing AQ-plus-Mesh with AQ alone from the same pre-input state changed a gate score in **452/480** comparisons and the selected route in **45/480**. These are short local counterfactuals within 80 sessions, not 480 independent experiments or separate full alternative histories. They show operational sensitivity, not a demonstrated improvement in prospective prediction.
- All **80/80** final primary responses were recorded as admitted by the Governor in this research run.

## An illustrative encounter

In `evaluation-00018`, after six observed interactions, the Amelia reader's highest goal hypothesis was **G5 at [8, 1]**, with probability **0.503**; the source later revealed G5 as its goal. Its next-intervention prediction was **West → North**, and its counterfactual prediction was **East → West**. Jevon returned North and West respectively. The matched linguistic reader also predicted both movements correctly, but ranked the adjacent goal G4 above G5; the history-and-maze reader treated G4 and G5 as a tie and its fixed tie rule selected G4.

This is a selected example of the desired form: a hypothesis about what the pattern is pursuing, and distinct predictions for two interventions. It is not representative evidence that Amelia generally identifies the goal better than the controls; across all sessions the linguistic reader identified 26 goals and the Amelia reader 20. The near tie between G5 and G4 also matters to the interpretation.

## How the run was conducted

Jevon ran in a separate process. It chose and committed to a private goal from eight public candidate locations. Six Amelia-selected interventions and source replies were recorded. Amelia's AQ-plus-Mesh receiver and a linguistic-input shadow started with matching recorded state and received the same history. The source's goal, answer probabilities and future response were withheld from the readers. The two matched reader families had equal-sized representations and the same training procedure; both also received the same history-and-maze information. Their parameters were trained on **96 completed calibration sessions**, then frozen and hashed before the fresh evaluation.

The evaluation used **117 attempts**, of which **37** were excluded before the outcome request by the declared public-geometry screen for near-automatic response predictions. The remaining **80** were completed. Calibration used 133 attempts for 96 completed cases, also with 37 screened out. Results apply to this screened population. Goals were selected in the source process; the realised evaluation counts ranged from 9 to 12 per goal.

Predictions were recorded and hash-locked before the source answered the primary and alternative interventions, then the source revealed the goal and salt. The saved journal contains 3,456 events. The GitHub audit checked all 176 completed calibration and evaluation cases, their commitments and local ordering. An independent recount of the saved evaluation records reproduced the counts and paired test. A separate local replay using the same source and receiver implementations reconstructed all **1,056** completed-case history interactions and matched-prestate counterfactuals, and all **80** evaluation forecasts. This is a reproducibility check, not an independent replication. These checks do not provide an external timestamp or adversarial process-isolation proof.

The protocol and code were committed before the fresh evaluation. Small exploratory engineering rehearsals had already been observed while the interface and screen were developed; the Git commit is not an independently registered study. The 80-session evaluation is fresh relative to those rehearsals, not a blind independent replication of the whole project.

## Interpretation and limitations

The task-specific interface can preserve interaction history and produce checkable predictions about a responsive non-language source. It performed much better than the intervention-and-geometry reference, and the source's input and Mesh contribution had observable local effects on Amelia's passage. The matched linguistic and history-and-maze results mean that these findings do not establish that the Numogram or Mesh caused the improved prediction.

The interpretation text is a fixed template built from each reader's selected goal; it was not independently rated for coherence or informativeness. One template defect is recorded: the intervention-and-geometry reference's generated sentence incorrectly says it used six observed interactions, although its goal prior was uniform and its response calculation did not use the six-turn history as a sequence. This wording error does not change the probabilities, choices or numerical scores. No independent intelligence or subjective experience can be inferred from the Jevon source.

GitHub run: https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46256594401  
Frozen run commit: `449f8b63edc0fe7dcb122f190353aabe5b11c6e8`  
Evidence commit: `098a48a3c0e1deedf18e2c0d1ff22e4f9dd1d5e1`  
GitHub Actions artifact SHA-256: `3ec63bf5178f99967198b1b14d4b9b4e66677946f82bcf33889dc9a9669d926c`.
