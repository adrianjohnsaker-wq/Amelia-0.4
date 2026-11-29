# Amelia–Numogram: nonstationary reciprocal interface series

**Date:** 29 November 2026  
**Purpose:** Test whether Amelia can receive and act on a responsive source's outputs, form a revisable interpretation, and predict the source's response to a new intervention. The central research aim is an interface through which unfamiliar information patterns may become organised enough to be encountered and interpreted as possible other minds.

## Result

The corrected run achieved complete source-event admission and produced prospective interpretations and intervention predictions. It did **not** demonstrate that the experimental Numogram/Mesh representation improves prediction or recovery over the matched readers. It also did not establish that the source is an independent mind or evidence of contact with the Outside.

The first 80-session run exposed a real receiver problem: 202 of 1,600 offered attention events remained queued when the sessions ended. Their AQ input-zone bias had nonetheless been supplied on the original step. A corrective replication used P3.16's existing strain-consolidation operation and extra governed steps when an event was deferred. No governor admission threshold was bypassed. With that explicitly modified schedule, **all 1,600 events in the fresh replication were admitted**: 1,558 immediately and 42 after 82 additional consolidation steps in total, at most four for any one event. The added steps repeat the event's AQ input zone and are a substantive experimental change to the substrate dynamics, not proof of parity with the deployed tablet runtime.

Both runs completed 48 calibration sessions and 80 separate evaluation sessions. They use different fresh hidden goals, switch times and public maze seeds and were not pooled. The corrected run followed inspection of the first result; it is an openly amended corrective replication, not a pristine first test or a controlled estimate of the effect of recovery scheduling itself.

## What was tested

Each source session consisted of 20 turns. A separately running, known Jevon maze model received a hidden goal, then switched to a different hidden goal between turns 8 and 12. An experimenter-built wrapper maintained an intervention-history-dependent resistance state and, at high resistance, selected Jevon's second-ranked legal response. The wrapper supplies the hysteresis; it should not be attributed to a newly discovered mind.

Five arms chose interventions using a common expected-information-gain rule: full P3.16 Numogram with the experimental AQ/Mesh adapter, an AQ/no-Mesh version, a matched linguistic action-and-response representation, an adaptive full-history-and-maze reader, and a recency-weighted reader. All readers had the same public map, candidate goals and known family of possible switches. The learned representations shared calibration and used a common adaptive history-and-maze inference prior. They never received the selected hidden goal or switch time until the session ended.

The **matched-input** analysis also fed the full arm's actual interaction history to the no-Mesh shadow and the other readers. Goal and response predictions were logged before the source responded. A different final intervention was tested on a clone of the same source state. This permits comparison under matched histories, conditional on the full arm's selected actions. The source and histories are engineered research analogues; this is Amelia 0.4's P3.16 research port and experimental adapter on GitHub, not the live tablet installation or a byte-identical implementation of it.

## Corrected replication: same-history results

The main outcome was time to the second of two consecutive correct guesses of the new hidden goal, measured over the first nine post-switch turns. Cases that did not recover within the window were censored at nine; lower restricted mean is faster.

| Reader | Restricted mean recovery, turns | No recovery within nine turns | Correct final alternative response |
|---|---:|---:|---:|
| Amelia + Numogram + experimental Mesh | 7.9375 | 63/80 | 48/80 (60.0%) |
| Amelia + Numogram, no Mesh | 7.7750 | 61/80 | 49/80 (61.3%) |
| Matched linguistic reader | 7.3625 | 55/80 | 48/80 (60.0%) |
| Adaptive full-history and maze reader | 7.5250 | 61/80 | 46/80 (57.5%) |
| Recency-weighted reader | 7.9000 | 63/80 | 50/80 (62.5%) |
| Uniform-goal prior, current intervention and map | 8.0375 | 69/80 | 38/80 (47.5%) |

For the primary full-minus-no-Mesh comparison, the difference was **+0.1625 turns** (session-bootstrap 95% interval −0.1875 to +0.5500; Holm-adjusted two-sided p = 0.442). For full-minus-linguistic it was **+0.5750 turns** (−0.0500 to +1.2125; adjusted p = 0.172). Positive values indicate slower full-arm recovery. Neither comparison supports the preregistered claim of superior full-arm recovery. The high censoring limits the precision of these comparisons.

The final alternative-intervention result for full versus the uniform-goal reference was +10/80, or +12.5 percentage points. A post-hoc paired bootstrap interval was −3.75 to +28.75 percentage points, and an unadjusted exact McNemar test gave p = 0.184. The other adaptive readers were close to the full arm. These results show that the interface made prospective predictions, not that its Mesh produced a unique predictive gain.

Across the nine post-switch turns in each session, the full arm correctly predicted 453/720 source responses and the matched linguistic and full-history readers each predicted 459/720; turns within a session are correlated and must not be treated as 720 independent trials.

## An encounter, with its limits

In evaluation session `evaluation-10001`, the hidden source goal changed from G4 to G3. After observing the interaction, the full reader's leading hypothesis became G3 with probability 0.242. At the next forecast its leading hypothesis changed to G6, and its predicted source response was wrong. Later, for an alternative final intervention **south**, it predicted **west**; the cloned source did respond **west**. The actual selected intervention was north, to which the source responded east.

This example was deliberately selected because it contains a correct revised hypothesis and a correct alternative prediction. It is illustrative rather than representative: the low goal confidence and subsequent change show that the interpretation was tentative and unstable. The hidden goal is experimental ground truth, not evidence of a mind.

## Source responsiveness and Mesh dynamics

The alternative source branch produced a different direction from the selected branch in **1,347/1,600** paired interventions, including **72/80** final pairs. The branches may put the source in different maze positions, so this demonstrates task responsiveness, not agency independently of geometry. The history-dependent wrapper changed Jevon's top-ranked choice on 3,445 of 8,000 arm-level source decisions by construction when its resistance condition applied.

The same-prestate Mesh-versus-AQ passage selected a different admitted-event destination on **187/1,600** turns in 59/80 sessions. The change in route-shift rate for the three turns after the switch versus the three before was +0.0167 (paired session-bootstrap interval −0.0417 to +0.0750). The empirical mutual information between a post-switch route shift and the first recovery on the next forecast was approximately **0.000876 bits**. That number is exploratory, the nonnegative estimator is biased upward in small samples, and the association does not establish that Mesh caused recovery. The original, uncorrected run had 180/1,600 local route changes, not a demonstrated causal benefit.

The active-intervention comparison had a serious limitation: **all five arms chose the same interventions on all 1,600 turns**, despite multiple eligible interventions being available each time. Their common policy's best expected information gain exceeded the second-best by more than 1e−8 on only 200 turns. This series therefore did not produce a meaningful comparison of different exploratory trajectories. The shared history-and-maze prior and the fact that the no-Mesh ablation also omits direct Mesh-serial features mean that the present comparison does not isolate route dynamics alone.

## The first run and evidence integrity

The initial run's full arm predicted 60/80 final alternative responses, compared with 60/80 for no-Mesh, 59/80 for matched linguistic, and 46/80 for the uniform-goal reference. Its mean recovery was 7.9375 turns, versus 7.9000 and 7.8875 for no-Mesh and linguistic respectively; 63/80 full sessions were censored. Three public layouts had appeared in engineering rehearsals with newly sampled hidden regimes. Excluding those layouts in a post-hoc sensitivity analysis left the interpretation of the primary contrasts unchanged. These first-run observations are preserved with the 202 queued events and should not be overwritten by the corrected run.

Every calibration and evaluation batch passed its journal audit. The independent recount reproduced the recovery, response and admission counts. Both combined GitHub Action archives were downloaded and checked against GitHub's SHA-256 digests; the five journals and both aggregate files in each archive were then checked against the committed branch copies. These checks support local consistency and ordering; the hash chain is not an independent wall-clock timestamp or adversarial isolation.

- [Original GitHub Actions run](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46263035370)
- [Corrected GitHub Actions run](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46264627133)
- [Research branch, protocol and committed results](https://github.com/adrianjohnsaker-wq/Amelia-0.4/tree/research/amelia-05-input-recovery-20261129/experiments/amelia_05_nonstationary_20261129)

The most direct next engineering problem is to create informative probes that actually distinguish candidate goals and response policies, while keeping the adaptive linguistic and history-and-maze readers matched. That would test whether the interface can develop an interpretation that improves a genuinely new intervention prediction, rather than relying on a policy that selects the same action for every arm.
