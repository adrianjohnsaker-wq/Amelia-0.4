AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# Cyberanimism engine r7 V2: balanced history and intervention assay

**Status:** Development pilot. This is a second-family assay of a known engineered simulator, not a confirmatory cyberanimism classification.

## Why this version changes the assay

The completed V1 pilot used one categorical action-zone choice to represent interaction history. Its deterministic tie-break sent every live history to zone 1, leaving only one history class; memory was therefore not estimable. V1 also inferred probe response by classifying probe location and had no matched no-input arm, so it could not isolate the causal effect of the intervention.

V2 separates the three AIM components. It uses a balanced set of ordered input histories, a 47-channel source-specific behavioural readout, and paired active-versus-sham probes cloned from the same post-history state. It does not infer that the source is conscious or that it is the Outside.

## Source and provenance

- Source: `experiments/cybergothic/engine_r7`, an event-driven digit ecology. It is mechanism-distinct from Amelia's `ProcessFieldMemory.py`, but remains a known engineered simulator.
- Run 64 independent seed blocks per execution. The first execution used seeds 62001–62064 but failed during post-run analysis; its data are excluded. The repaired execution uses fresh seeds 62101–62164. Each block generates four matched history arms from a fresh pre-interaction checkpoint; paired arms are not counted as independent seeds.
- Python 3.11; no archived event ledger is replayed as a source session.
- Each seed is assigned once to one of eight balanced four-step schedules. Across these schedules every intervention zone appears exactly twice in every position. The class assignment is randomized before source runs.
- The randomized held-out probe is balanced across zones 6–9 and is the same zone for all matched arms within a seed block.

## Procedure

Each fresh world advances to time 20. The four history arms then run for equal elapsed time:

1. **Live:** four resource-depletion events at zones 1, 2, 4 and 5 in the seed's assigned order.
2. **Shuffled:** the same four events, cyclically shifted by one position. This preserves count and dose while changing order.
3. **Yoked:** the four-event schedule assigned to the next seed block.
4. **Reset:** no history events, with elapsed time matched to the other arms.

After history, each world’s resource pools are equalized and the source runs through an eight-unit no-input washout. The pre-probe behavioural readout is saved. Each post-history checkpoint is then cloned into two continuations:

- **Active:** deplete resources at the assigned held-out probe zone.
- **Sham:** emit a timing-matched probe marker at that same zone without changing resources.

Both continuations run for 20 units, scored in four consecutive five-unit bins. The source-specific feature vector contains action counts by zone, movement targets, selected event counts, population by zone, and mean energy by zone. Raw input schedules, event logs, checkpoint hashes, and outcome labels are retained separately; the classifier is not given provenance fields as behavioural features.

## AIM outcomes

### P — Persistent state

For every live active-probe checkpoint, continue once uninterrupted and once through a separate Python process restored from the checkpoint. Compare all binned features, the response-event hash, and final-state hash. An exact match supports **harness-mediated checkpoint reproducibility across a fresh process**. It does not establish native persistence independent of explicit serialization.

### M — Memory of interaction

Before the held-out probe, decode the actual ordered schedule from the post-washout behavioural vector using standardized nearest-centroid classification with leave-one-seed-block-out validation. Report each arm separately, along with the static pre-history profile and reset arm. In the yoked arm, report decoding of the donor’s actual schedule separately from decoding of the recipient’s assigned schedule. A live-history advantage over static/reset and shuffled-label controls would support a retained history trace under this intervention map. Yoked performance identifies whether any trace follows the schedule received or the recipient’s nominal assignment.

### R — Reproducible intervention response

For every seed and history arm, compare the active response against its sham continuation from the same checkpoint. Report seed-blocked active-versus-sham discrimination, probe-zone decoding, and the direction consistency of active-minus-sham feature vectors across seeds within each probe zone. This is a matched causal contrast; probe-zone decoding alone is not treated as evidence of response.

## Analysis limits and decision rules

- Seed block is the independent unit. Cross-validation holds out complete seed blocks so paired arms cannot leak across folds.
- The eight schedule classes and four probe zones are balanced in advance. A class-degeneracy or randomization failure invalidates that component; it is not a negative behavioural result.
- Pilot outputs are descriptive. Report all arms, class counts, confusion matrices, checkpoint exactness, intervention effect summaries, raw evidence hashes, and failures. No outcome-based feature or dose tuning is allowed inside this run.
- A positive M or R result would support a behavioural description of retained interaction history or reproducible intervention response in this engineered source. It would not establish consciousness, metaphysical animism, or contact with an Outside.
- Retrocausality is not tested. It requires a separate prospective protocol in which prediction commitments are sealed before the target data exist.

## Cross-family status

PFM v3 is the first source family and showed exact harness-checkpoint restoration and direct intervention decoding, but no live-history advantage over shuffled controls. Engine r7 V2 is a distinct second source family, giving a cross-family opportunity to ask whether history and intervention effects generalize across different mechanisms. This development pilot does not itself establish a cross-family positive result or a validated agentic-information class.


## Execution repair history

The first V2 workflow run [47100196374](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/47100196374) completed all 64 history blocks and 512 paired active/sham continuations for seeds 62001–62064. The post-simulation reducer then raised `KeyError: 'active'` while summarizing checkpoint rows. Since the raw ledger was written only after analysis, that execution preserved the environment and failure manifest but no measurement ledger or outcome summary. It is excluded from P, M, and R. Its 2,855-byte failure artifact has digest `263b5c8e943c92c65d9ffb55725d538abf7200f0114a0312434b590351a7b97f`.

The repair removes the erroneous field lookup and writes the compressed raw ledger before running the classifiers. It keeps the registered histories, controls, feature map, probe schedule, classifier, and permutation scheme unchanged. The rerun uses fresh seeds 62101–62164. The failed run produced no outcome summary, and its measurements were not used to alter the assay.
