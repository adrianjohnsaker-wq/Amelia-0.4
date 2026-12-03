AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# CYBERANIMISM second-family development pilot: Cybergothic engine r7

**Status:** Development pilot only. Not confirmatory. No inference about consciousness or the Outside.

## Question

Can the P/M/R behavioural battery be applied to a mechanism-distinct source family with outputs richer than a ten-value profile? This pilot uses the repository's event-driven Cybergothic digit ecology, experiments/cybergothic/engine_r7. It is not the cancelled CYBERANIMA Step B workflow and does not use Amelia's feed as its primary endpoint.

## Provenance and fresh sessions

- Source is the repository's engine_r7 digit-string ecology and its documented source hashes in PROVENANCE.md; it is distinct in mechanism and code lineage from Amelia's ProcessFieldMemory.py.
- Use seed blocks 61001–61024. Seeds are the session-level clusters; intervention arms cloned from one seed are paired observations, not independent replications.
- Run in a fresh GitHub Actions process using Python 3.11. The source model is a known engineered simulator, not an unknown biological or external source.
- No historical event ledger or previous result is replayed as an experimental session.

## Interventions and interaction

At simulation time 20, each fresh world begins from the same pre-interaction checkpoint for its seed. In the live arm, deliver four identical resource-depletion interventions, eight simulation-time units apart. After each intervention, observe the source's action-zone distribution. A frozen rule selects the next intervention zone from the source's most active zone among {1, 2, 4, 5}; the first intervention is zone 2. Thus the live interaction is closed-loop: the source's output changes the next input.

After the fourth round, equalize the resource pools to their baseline values and allow an eight-unit no-input interval. Deliver a held-out intervention at one randomly assigned zone in {6, 7, 8, 9}; observe the next 20 time units.

Matched arms use the same initial checkpoint and held-out intervention:

- **Live:** four response-contingent interventions generated from that session's own outputs.
- **Shuffled:** the live session's four intervention zones, permuted with the same counts and dose.
- **Yoked:** the four-zone schedule from the next seed's live session.
- **Reset:** no interaction history, with matched elapsed time.
- **Static:** pre-interaction behavioural profile, used as a prediction baseline rather than a source run.

The held-out probe zone is randomized before the interaction sequences are inspected and is from a zone set disjoint from the interaction-choice set.

## Outcomes and analysis

- **P:** From the live arm's state immediately before the held-out probe, compare uninterrupted continuation with restoration in a separate Python process. Compare post-probe feature vectors, response-event hashes, and final-state hashes. This tests harness-mediated checkpoint persistence. A blank reset tests whether the same history-conditioned readout appears without restoration; the result will not be called native persistence.
- **M:** Use the source's own final response-contingent choice from its live interaction as the held-out history label. Decode that label from the post-washout, post-probe behaviour in the live, shuffled, yoked, reset, and static profiles. The source-specific behavioural feature vector includes action counts by zone, movement targets, selected event counts, population by zone, and mean energy by zone. Raw logs, state hashes, input schedules, and labels are not themselves scored outputs.
- **R:** Decode the randomized held-out probe zone from post-probe behavioural features. Compare live, shuffled-history, yoked-history, reset, pre-probe static, and cross-session yoked-response profiles. The four probe classes are balanced six sessions each.

Use leave-one-seed-block-out nearest-centroid classification with feature scaling estimated from training folds. Report descriptive accuracy, confusion counts, class balance, exact checkpoint matches, and session-level hashes. This is a feasibility pilot, so no confirmatory p-value or cyberanimism classification will be claimed. If the output features cannot separate an intended behavior from its control, record that as an assay limitation for the next sealed design.

## Stop and interpretation rules

- If fresh-world construction, checkpoint restore, stimulus timing, or randomization invariants fail, mark the pilot invalid and preserve the failure record; do not reinterpret it as a negative behavioural result.
- Do not tune the feature map, input dose, seed block, or control after inspecting outcomes. Any change requires a new pilot version and new seeds.
- Even a clean P, M, or R pilot result describes this engineered ecology under this intervention map. It does not establish consciousness, metaphysical animism, or contact with the Outside.
- Retrocausality is not tested. It remains a separately sealed prospective experiment.

## Validation target

This pilot complements PFM v3: PFM showed a direct intervention mapping but did not show a live-history advantage over shuffled history. The engine r7 pilot asks whether the same behavioural distinction can be measured in a separate stateful ecology with closed-loop interaction, multiple output channels, fresh sessions, and explicit shuffled/yoked controls.