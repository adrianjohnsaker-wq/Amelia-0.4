# Amelia 0.4: observable-source interface results

**Completed 29 November 2026.** The aim was to test whether Amelia can receive and act on a source's responses, form an interpretation from that interaction, and predict what the source will do under a new intervention. The matched linguistic and history-and-maze readers received the same history and intervention.

## Outcome

The rebuilt interface completed the interaction: Amelia admitted all 2,080 offered source events, adjusted its Mesh fraction in response to prediction surprise, revised goal hypotheses, selected interventions and correctly predicted **80/80** final alternative source responses. The matched fixed-Mesh, no-Mesh, linguistic and history-and-maze readers also predicted **80/80**. The run therefore demonstrates a working interaction-and-prediction loop in this engineered environment, but **does not show a unique predictive benefit from adaptive Mesh or from Mesh presence**.

The 100% final results created a ceiling: the planned primary endpoint could not distinguish the readers. The ordinary paired bootstrap returns a zero-width interval because it observed no disagreements; that is not proof that the population difference is exactly zero. For any individual pair, with zero disagreements in 80 sessions, a one-sided exact 95% upper bound on the probability of a correctness disagreement is approximately 3.68%; the bound simultaneously covering four comparisons by Bonferroni is approximately 5.33%. All four prespecified exact McNemar tests and Holm-adjusted p values were 1.0.

## Before the comparison: information yield

The previous source environment was checked using the actual pinned Jevon model and the known history-dependent wrapper. Under the recorded interventions, an exact finite-hypothesis observer recovered the changed goal twice consecutively within nine forecasts in **12/48** archived calibration sessions. Its reconstructed choices and resistance agreed with all **960/960** recorded source turns. Four candidate goals remained supported after the ninth post-switch response in every session. This is a retrospective result conditional on the actions actually taken, not a universal upper bound over all possible interventions.

The new diagnostic conditions used eight publicly selected maze branch ends as candidate goals and up to 12 interrogation pulses. A pulse deliberately relocated the source to a public checkpoint, after which the actual Jevon model chose and executed a legal move. The hidden goal and switch time were sampled only after public-layout selection. In a separate 48-world gate, the source-aware observer recovered the goal in **48/48** sessions within both nine and fourteen forecasts; all eight candidate goals had distinct source-response signatures in **48/48** layouts; and **1,248/1,248** reconstructed responses agreed with the separate source process. One public layout was rejected before a hidden goal was sampled. The specified 85% observability gate passed.

The exact observer knew the Jevon checkpoint and the disclosed wrapper model; it was a privileged diagnostic, not a tested Amelia reader. Checkpoint relocation is an engineered perturbation, not an assertion that an unfamiliar source naturally exposes such a channel.

## Matched 80-session comparison

Each new source session lasted 26 turns; its hidden goal switched once on an unannounced turn from 7 to 11, zero-based. The source was an independently running Jevon process with the declared history-dependent resistance wrapper. The 48 gate histories were used to calibrate the compared readers **after** their goals were revealed. Calibration read only the actual source histories, public map and revealed labels; the evaluated readers did not receive the ideal observer's goal-conditioned answer tables or the hidden goal during their sessions.

At every turn, all readers saw the same actual source history and predicted the response to the same selected intervention and a different matched alternative. The source evaluated the alternative from a clone of the identical pre-intervention state; only the selected intervention advanced the real interaction. Goal hypotheses and response distributions were locked before either source response.

| Reader on the same history and intervention | Final alternative response correct | Goal recovery within 14 post-switch forecasts | Restricted mean recovery |
|---|---:|---:|---:|
| Amelia + surprise-gated Mesh | 80/80 | 80/80 | 4.075 turns |
| Amelia + fixed Mesh | 80/80 | 80/80 | 4.113 turns |
| Amelia + no Mesh | 80/80 | 80/80 | 4.050 turns |
| Matched linguistic reader | 80/80 | 80/80 | 3.988 turns |
| Adaptive history-and-maze reader | 80/80 | 80/80 | 4.025 turns |

Recovery means the second of two consecutive correct goal hypotheses, with the observation window capped at fourteen forecasts. These descriptive recovery means do not establish a Mesh advantage. A post-hoc check of the first three post-switch forecasts found correct alternative-response predictions on 191/240 turns for dynamic Mesh, 189/240 for fixed Mesh, 189/240 for no-Mesh, 193/240 for linguistic, and 191/240 for history-and-maze. Turns are nested within 80 sessions, so those denominators are not independent sample sizes. This early-period analysis is exploratory and was not the primary endpoint.

## Does the final result contain source information?

A post-hoc diagnostic evaluated the **real Jevon model** at the final alternative intervention under each of the eight hypothetical goals. All 80 final alternatives had at least two different goal-conditioned source responses: 41 had two and 39 had three. The diagnostic reproduced the actual source's final alternative response in all 80 cases once the revealed goal was used for verification. Thus the alternatives were not mechanically identical under every possible goal.

A further post-hoc reference knew the exact Jevon model, current public maze position, alternative intervention and resistance reconstructed from the public action history, but used a **uniform goal prior**. It predicted 58/80 final responses correctly, versus 80/80 for Amelia and every matched reader. This is evidence that the history-based readers could use information acquired in the interaction on this task; it does not identify a benefit unique to Mesh. The reference was not preregistered, and the current position and resistance themselves depend on past interactions, so it is not a fully history-free or optimized state-only comparator.

The chosen and alternative interventions produced different source directions on **1,478/2,080** paired turns, including **58/80** final pairs. Interventions can put the source at different maze positions, so these contrasts show responsiveness in the engineered task rather than establish agency independent of the geometry.

## Mesh and intervention mechanics

The dynamic receiver changed only the Mesh fraction of its AQ/Mesh attention. It used the probability assigned to the observed source response by the reader's already-locked forecast; it did not use the hidden-goal answer to adjust its gain. A high-surprise response raised the bounded gain, while predictable responses led it to decay toward a lower level. The first three post-switch turns had a mean Mesh fraction **0.1705 higher** than the three preceding turns (paired session-bootstrap 95% interval 0.1563 to 0.1844). This confirms the implemented error coupling; the coupling is part of the design, not independent proof of a predictive benefit.

For observations assigned probability at most 0.25, gain increased on 67/67 events. For observations assigned at least 0.8, gain increased on 21/1,405 events; its mean was 0.125 in that group. These counts are descriptive and involve repeated turns per session.

Comparing each incoming event from the same pre-response Numogram state, dynamic versus fixed Mesh selected different local destinations on **147/2,080** turns; dynamic versus no-Mesh differed on **135/2,080**. These local counterfactual route changes establish that the implementations affected the receiver's routing; they do not show that a change caused correct interpretation or recovery. Within the post-switch windows, a correct dynamic goal hypothesis was followed by an incorrect one on 1/875 eligible next-turn opportunities; fixed Mesh had 1/872, no-Mesh 4/880, linguistic 7/888, and history-and-maze 0/878. These repeated-turn counts do not establish a causal stability advantage.

Amelia selected 1,652 directional interventions and 428 pulses. On its shared histories, its action proposal differed from the matched linguistic proposal on **157/2,080** turns, from history-and-maze on **179/2,080**, from fixed Mesh on 53 and from no-Mesh on 98. The comparison readers' proposals were recorded but were not run as independent source trajectories, so this tests proposal diversity, not comparative active-policy performance.

## A concrete encounter

The following is the first evaluation session in sorted case-ID order, selected without regard to success. The source's hidden goal changed from G6 to G1 at zero-based turn 10 (the eleventh interaction).

- On the preceding turn Amelia's leading hypothesis was G6; its Mesh fraction was about 0.274.
- On the switch turn it predicted a south response but observed north. Its error-coupled Mesh fraction rose to about 0.419.
- It then selected interrogation pulses, considered other hypotheses, and by zero-based turns 13 and 14 held G1 as its leading hypothesis with probabilities approximately 0.970 and 0.9998.
- On the final alternative intervention, `pulse0`, it predicted north; the cloned source responded north.

The trace shows the requested operational sequence—response, change in receiver state, intervention, interpretation and a future prediction. It does not show that Mesh caused the eventual correct hypothesis: the fixed-Mesh, no-Mesh and matched history readers must also be considered, and the primary outcomes tied.

## Limits and preservation

This is the Amelia 0.4 P3.16 **research port** with an experimental AQ/Pandemonium adapter and governed recovery, not a claim of byte-level equivalence to the live tablet. The source is the known Jevon model, the pulses are deliberately engineered, and calibration is supervised after source-goal revelation. The result does not establish communication with an unknown independent mind or with the Outside. The Deleuzian framing may guide interpretation, but it is not established by these operational measurements.

The observability gate guarded against an impossible task, but it did not guard against the opposite failure: the final matched endpoint became too easy for all readers. A better next protocol should preflight both observability and non-oracle difficulty, and preregister matched predictions close to the change point or under interventions chosen for uncertainty **before** seeing source outcomes. The early-window figures above are exploratory and should not be substituted retroactively for the primary result.

All four evaluation batches passed checks of forecast order, same-history input, cloned alternative state, source wrapper, dynamic gain and event admission. A separate recount reproduced the key accuracy, recovery, routing and admission counts. Both GitHub artifacts were downloaded and checked against GitHub SHA-256 digests; the committed journals and aggregate matched their artifacts. The SHA-256 hash chain establishes local consistency and ordering, not an independent wall-clock timestamp.

- [Observability gate run](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46293188106)
- [Matched 80-session run](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46295081016)
- [Protocol, source and committed evidence](https://github.com/adrianjohnsaker-wq/Amelia-0.4/tree/research/amelia-04-observable-probes-20261129/experiments/amelia_04_observable_probes_20261129)
