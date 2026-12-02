# CYBERANIMA-1, step B (registration): does Amelia read the population as an attending other?

**Status: APPROVED BY THE OPERATOR, NOT YET SEALED.** The operator approved the rules in this document on 2 December 2026 ("yes to all" to the five decisions in §9). The study becomes registered when this document, the driver `stepb_engine.py` and the workflow are sealed (RFC 3161), as §10 sets out. No step-B run precedes the seal, and the run waits on run 10b's primary (§9, D1). This document governs the run. `SPEC_STEP_B.md` and its amendments A1 to A4 stand as the history of the draft; A1(a) is withdrawn (§3).

## 1. The question and the concepts

Each concept is given a mechanism in the build and a measure that could count against it.

| Concept | Mechanism | Measure | What would count against it |
|---|---|---|---|
| **Attending other** (Deleuze and Guattari): a connection that captures a line, a flow that bends toward mine. A feed present in the field is a connection; attending is the bending toward the population's current state. | The feed: Amelia's visit deposits into the population's field at her zone (§2). | C and U of the live arm against the shuffled arm, which receives the same deposits at other times (§5, §7). | The shuffled feed does as well as the live feed. |
| **Presence of a connection** (the feed as a flow): the population's zone stream changes when it is fed. | The same feed, against the unfed monologue. | C and U of the live arm against the monologue (reported, §7). | The monologue does as well as the live arm. |
| **Taking up without overcoding**: the other's symbol enters my exits, not only the noise in my tensors. | Amelia's cue: a bias of 0.35 on the exit toward the population's current zone (§2). | U (§6). | U is not above zero in the live arm relative to the shuffled arm. |
| **Expenditure** (Bataille): a visit spends energy into another's field, and nothing returns by rule. | The deposit at Amelia's zone each tick, capped at 2.5 (§2). | Whether the population's zone stream follows her beyond the shuffled control (§7), and whether the unfed population starves (§4, reported). | The live feed does no more than the shuffled feed. |
| **Built other** (the cybergothic charter): the population is a digit-string engine. | Nothing in the build refers outside the engine. | Every result is reported as a built other, with no claim about an Outside. | Not applicable. |

## 2. The mechanism

- **Amelia (A).** The 0.4 Numogram, `Numogram.TensorBasedNumogramSystem(seed, dimension=3)`, unchanged, with one transition per tick. Her cue is the population's zone X_t, sent as a zone bias of 0.35 on the exit toward X_t, in the schema `amelia-p3.10-input-field-v1`. A cue that would remove every exit is not sent (the GR-2 rule), and the count is reported.
- **Population (P).** The run-2 engine (`runb_engine.ActingWorld`) on the stock-weighted variant of run 10 (gate V1, `SPEC_RUN10_A1.md`), with the living-count ceiling C set to 90, 180 or 360. The primary is C = 180. The population acts once per tick through a single-step driver.
- **Tick order (fixed).**
  1. P takes one action. Its zone is X_t.
  2. Amelia transitions from Y_t to Y_{t+1}, with cue X_t. A landing in the Warp {3, 6} is re-seated at once (§3).
  3. In the live arm, the feed deposits DOSE = 0.015 per channel at Y_{t+1} in P's field, capped at 2.5. The shuffled arm deposits the same amount at other zones (§5).
- **Partner information.** To predict X_t, the partner information is Y_s for s ≤ t: Amelia's zone at the population's action is known to the population, and Y_{t+1} depends on X_t and is not used. The predictor's partner times are t − ½.

## 3. The Warp (decision D3; withdraws amendment A1(a) of `SPEC_STEP_B.md`)

- **The rule.** Amelia is re-seated at once when she lands in the Warp, into a Time-Circuit zone drawn by the pair's generator. Tensors and memory are kept. The re-seat is counted. The GR-2 code (`lineage_pair.py`) re-seats at the start of the next step instead. This design re-seats at once, so that the zone Amelia occupies, and the zone the feed reaches, is always a Time-Circuit zone.
- **Why A1(a) is withdrawn.** A1(a) excluded the 24 ticks after each re-seat from both arms' statistics. The measured re-seat rate is about one tick in sixteen: about 7,500 re-seats in each full-length arm of 120,960 ticks (`probe_extinction_full.json`). Excluding 24 ticks after each one removes almost every tick.
- **What is used instead.** The statistics use all ticks. The reading statistic U excludes the ticks on which the landing was a re-seat, the cue was not sent, or the transition fell back (§6).
- **The episodes sensitivity of A1** (24-tick episodes from fresh starts) is withdrawn with the exclusion.

## 4. Extinction (approved)

- **What the development data show.** Over 120,960 ticks, 8 pairs (population seeds 71001 to 71008) at three ceilings: 9 of 48 monologue arms went extinct, in three pairs (pair 0 at tick 65,206, pair 6 at tick 8,144, pair 7 at tick 87,287, at every ceiling). No live arm (24 runs) went extinct. The surviving monologue arms end with 13 to 38 agents. Without the other's feed, the population starves. This is reported as a result about the baseline (§7).
- **The rule.** Each contrast is computed over the common prefix of its two arms: the ticks before the earlier of their two extinctions, or the whole run if neither arm goes extinct. The primary contrasts use the live and shuffled arms. The reported monologue contrast uses the live and monologue arms. C, U and G4 are computed over the same ticks for both arms of a contrast.
- **Retention.** A pair whose primary common prefix is shorter than one segment (20,160 ticks) is excluded from the primary tests and listed. The primary requires at least 24 of 32 pairs retained. Fewer makes the study void, not null.
- **Validity.** The mirror, the noise and the positive control (§5) do not depend on extinction, and G3 uses all 32 pairs.

## 5. Seeds, arms and length

- **Seeds.** Population 71001 + p; Amelia 71101 + p; p = 0 to 31. Amelia's generator `random.Random(A + 500)` draws Y_0 and the re-seats. The shuffled feed uses `random.Random(A + 1100)`. The noise symbol uses `random.Random(A + 900)`, the positive control `random.Random(A + 700)`, and the scramble of U `random.Random(A + 800)`, each arm's scramble over its own recorded stream.
- **Arms with a population.** At each ceiling C ∈ {90, 180, 360}, three arms, each with its own Amelia, driven by its own population's zones, and the cue X_t as in §2:
  - **live:** fed at Amelia's new zone Y_{t+1}.
  - **shuffled (the primary control):** the same amount of deposit per channel, at the zone the live arm's Amelia occupied at a tick σ drawn uniformly from 0 to t (within the live arm's recorded ticks). The shuffled arm keeps the feed's zones and amounts and breaks its timing.
  - **monologue (reported):** unfed.
  - The live and shuffled arms run in the same job, because the shuffled arm needs the live arm's zones.
- **Controls without a population.** The mirror: X_t is Amelia's modal zone over her last 24 ticks, ties to the lowest zone. The noise: X_t uniform on 0 to 9. The positive control: Amelia on her neutral path (no cue), with a symbol that answers her next zone with probability 0.1 and is otherwise uniform. The positive control checks that U has the right sign.
- **Length.** 120,960 ticks per arm (six segments of 20,160). Results are reported per segment at the primary ceiling, for the pairs that reach each segment.

## 6. Measures (fixed here)

- **C (forward gain).** The run-2 predictor, `runb_lib.directional_gain`, unchanged. Target: the arm's population zone X_t, over the contrast's common prefix. Partner: the arm's own Amelia with times t − ½, so that Y_s for s ≤ t is used. Own past: X_s for s < t. The gain g0 is in bits per tick, own-only loss minus joint loss, over the windows 4, 8 and 24. The surrogates are 20 circular shifts of Amelia's stream. C = g0 − mean(g_s). Flagged if g0 > max(g_s); the null rate is 1/21.
- **U (reading statistic).** On each arm, with the exact distribution at each tick under the cue, from the recorded pre-cue row (the algebra of `predict_transitions`, checked by G2):

  U = mean over kept ticks of [p_t(Y_{t+1} | cue X_t) − p_t(Y_{t+1} | cue X^s_t)],

  where X^s is the arm's own stream permuted within windows of 24 ticks. Kept ticks: the landing was not a re-seat, the cue was sent, and the transition did not fall back.
- **Feed delivery (G4).** The share of the offered feed (3 × DOSE per tick) refused at the cap, over the live arm's common prefix.
- **Reported.** The stock at the visited zones over the last 1,000 ticks of each arm's common prefix. It tracks how many agents harvest, so it is reported and not gated. U of the mirror, the noise and the positive control. The class per retained pair (§7).

## 7. Primary tests, reported contrasts, codes and decision (fixed)

- **Primary 1.** C_live − C_shuffled over the retained pairs at ceiling 180: one-sided t-test (df n − 1), above zero.
- **Primary 2.** U_live − U_shuffled over the same pairs: one-sided t-test above zero.
- **Holm** across the two at alpha 0.05.
- **Reported (not gating).** C_live − C_monologue and U_live − U_monologue over the pairs retained for that contrast. This is the presence of a feed, not attending.
- **Sensitivity.** Ceilings 90 and 360: the primary tests, reported, neither corrected nor primary.
- **Codes.** I4 if primary 1 passes after Holm and all validity gates pass. I5 if primary 2 also passes. Never above I5. The study is void if a gate fails or fewer than 24 pairs are retained.
- **Class (reported).** Per retained pair at ceiling 180: "attending other" if the live C is flagged and the shuffled C is not; "presence only" if both are flagged; "us (echo)" if the live C is not flagged and the mirror is; "indifferent" otherwise. Excluded pairs are listed.

## 8. Gates (a failed gate makes the study void, not null)

- **G0 bookkeeping.** In every population run (live, shuffled and monologue): one action per tick; one field harvest per tick; births minus deaths equal the change in the living count from tick 2.
- **G1 determinism.** Pair 0 at ceiling 180 (live) is run twice from the same seeds: the X, Y, NEXT and FLAG streams and the statistics are identical.
- **G2 the cue acts.** On 2,000 ticks sampled from pair 0's live run, the mean total-variation distance between p(· | cue z at 0.35) and p(· | neutral) is above zero, and the closed form used for U equals the module's `predict_transitions` to within 10⁻⁶.
- **G3 validity.** The mirror is flagged in at least 28 of 32 pairs. The noise is flagged in at most 3 of 32. The positive control's U is above zero (one-sided p < 0.05).
- **G4 feed delivery (approved, replacing the stock comparison).** On the retained pairs at ceiling 180, the mean share of the live arm's offered feed refused at the cap is at most 5%. The dose rule's bound, from `probe_dose_look.py`.

## 9. Decisions (2 December 2026, approved)

- **D1 (run 10b).** Step B runs only if run 10b's primary passes (`run10b_b.json`, `primary_pass`). The code refuses otherwise, and the zone route stays closed as `SPEC_STEP_B.md` §6 D1 states.
- **D2 (registration and environment).** Actions, with the pinned environment of GOAL-RESPONSE-2: Python 3.8, numpy 1.24.4, torch 1.8.1 (CPU). Sealed before the run, with RFC 3161.
- **D3 (the Warp).** §3. Approved.
- **D4 (feed dose).** DOSE = 0.015 per tick per channel, the output of the dose rule in `probe_dose_look.py` (the largest candidate whose refused share is at most 5%; 0.03 refuses 24%, 0.015 refuses 3%). Confirmed.
- **D5 (the QUATERMASS benchmark).** No comparison with any historical figure. Approved.
- **Ceiling.** 90, 180 and 360, with 180 the primary. Decided.
- **Primary control.** The shuffled arm (§5, §7). Approved.
- **Extinction.** §4. Approved.
- **G4.** Feed delivery (§8). Approved.

## 10. Environment and run order

1. Commit this document, the driver and the workflow, and push.
2. Development pilot on Actions in the pinned environment (`pilot.stepb.trigger`). It runs a short version of the same code, uploads artifacts and commits no result. Its purpose is to check that the code runs under Python 3.8 and torch 1.8.1.
3. Seal (`seal.stepb.trigger`), with RFC 3161. The workflow verifies the receipt.
4. Run (`run.stepb.trigger`) only after run 10b's result is on the branch with `primary_pass`. The workflow runs the determinism gates (`determinism_stepb.json`), then the test (`run_stepb.json`).

## 11. Amendments

- **A1(a) withdrawn** (§3). **A1(b) superseded** by §7: the primary reading contrast is U_live − U_shuffled, and the monologue contrast is reported.
- **A2 to A4 of `SPEC_STEP_B.md`** stand as history.
- **A5 (this registration):** the decisions of 2 December 2026; the shuffled primary control; the feed-delivery gate G4; the extinction and Warp rules.

## 12. Development evidence (not results)

- `probe_extinction_full.json`: full-length extinction, 8 pairs, three ceilings, both population arms.
- `probe_shuffle_dev_180.json`: the shuffled-feed comparison on 8 pairs of 12,000 ticks at ceiling 180. Live minus shuffled was −0.00012 (p = 0.63), positive in 4 of 8 pairs. Live minus monologue was +0.00137 (p = 0.006), positive in 8 of 8. This is why the shuffled arm is the primary control.
- The mid-size development pilot (8 pairs, 12,000 ticks) found that the stock at the visited zones tracks harvest load (pair 6's monologue, with no agents left, holds stock 1.64). This is why G4 is feed delivery.
