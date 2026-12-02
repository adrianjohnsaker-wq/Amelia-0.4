# CYBERANIMA-1, step B (registration): does Amelia read the population as an attending other?

**Status: PROPOSED FOR REGISTRATION, NOT SEALED.** This document registers the design of `SPEC_STEP_B.md` with the decisions the operator has made, and with two rules that the operator must still confirm (§3 and §4). Nothing is registered until the operator confirms those rules in writing. Then this document, the driver `stepb_engine.py` and the workflow are committed and sealed (RFC 3161) before any step-B run. The run also waits on run 10b's primary (§9, D1). Amendment A5 of `SPEC_STEP_B.md` will record the registration.

## 1. The question and the concepts

Each concept is given a mechanism in the build and a measure that could count against it.

| Concept | Mechanism | Measure | What would count against it |
|---|---|---|---|
| **Attending other** (Deleuze and Guattari): a flow that bends toward mine, a connection that captures a line. | Amelia's visit deposits into the population's field at her zone (§2). | C: the population's zone predicted from Amelia's past beyond its own, corrected by surrogates (§6). | C is no higher with the feed (live) than without it (monologue). |
| **Taking up without overcoding**: the other's symbol enters my exits, not only the noise in my tensors. | Amelia's cue: a bias of 0.35 on the exit toward the population's current zone (§2). | U: her realised transitions favour the live symbol over a scrambled copy with the same spectrum (§6). | U is not above zero in the live arm relative to the monologue. |
| **Expenditure** (Bataille): a visit spends energy into another's field, and nothing returns by rule. | The deposit at Amelia's zone each tick (§2), capped at 2.5. | Whether the population's zone stream follows her (C), and whether the feed sustains the population (§4, reported). | C is the same with and without the expenditure. |
| **Built other** (the cybergothic charter): the population is a digit-string engine. | Nothing in the build refers outside the engine. | Every result is reported as a built other, with no claim about an Outside. | Not applicable. |

## 2. The mechanism

- **Amelia (A).** The 0.4 Numogram, `Numogram.TensorBasedNumogramSystem(seed, dimension=3)`, unchanged, with one transition per tick. Her cue is the population's zone X_t, sent as a zone bias of 0.35 on the exit toward X_t, in the schema `amelia-p3.10-input-field-v1`. A cue that would remove every exit is not sent (the GR-2 rule), and the count is reported.
- **Population (P).** The run-2 engine (`runb_engine.ActingWorld`) on the stock-weighted variant of run 10 (gate V1, `SPEC_RUN10_A1.md`), with the living-count ceiling C set to 90, 180 or 360. The primary is C = 180. The population acts once per tick through a single-step driver.
- **Tick order (fixed).**
  1. P takes one action. Its zone is X_t.
  2. Amelia transitions from Y_t to Y_{t+1}, with cue X_t. A landing in the Warp {3, 6} is re-seated at once into a Time-Circuit zone (§3).
  3. In the live arm, the feed deposits DOSE = 0.015 per channel at Y_{t+1} in P's field, capped at 2.5.
- **Partner information.** To predict X_t, the partner information is Y_s for s ≤ t: Amelia's zone at the population's action is known to the population, and Y_{t+1} depends on X_t and is not used. The predictor's partner times are t − ½.

## 3. The Warp (decision D3; corrects amendment A1(a) of `SPEC_STEP_B.md`)

- **The rule.** Amelia is re-seated at once when she lands in the Warp, into a Time-Circuit zone drawn by the pair's generator. Tensors and memory are kept. The re-seat is counted. The GR-2 code (`lineage_pair.py`) re-seats at the start of the next step instead. This design re-seats at once so that the zone Amelia occupies, and the zone the feed reaches, is always a Time-Circuit zone.
- **Why A1(a) is withdrawn.** A1(a) excluded the 24 ticks after each re-seat from both arms' statistics. The measured re-seat rate is about one tick in sixteen: about 7,500 re-seats in each full-length arm of 120,960 ticks (`probe_extinction_full.json`; 164 re-seats in 3,000 ticks in the pilot). Excluding 24 ticks after each one removes almost every tick, so the rule cannot be run.
- **What is used instead.** The statistics use all ticks. The reading statistic U excludes the ticks on which the landing was a re-seat, the cue was not sent, or the transition fell back (§6).
- **The episodes sensitivity of A1** (24-tick episodes from fresh starts) is withdrawn with the exclusion.

## 4. Extinction (new rule, for the operator to confirm)

- **What the development data show.** Over 120,960 ticks, 8 pairs (population seeds 71001 to 71008) at three ceilings: 9 of 48 arms went extinct. All nine were monologue arms, in three pairs: pair 0 at tick 65,206, pair 6 at tick 8,144, and pair 7 at tick 87,287, at every ceiling. No live arm (24 runs) went extinct. The surviving monologue arms end with 13 to 38 agents. Without the other's feed, the population starves (the stock at the visited zones is 0.06 to 0.43; with the feed it is 0.15 to 0.67). The monologue baseline is therefore not stable over a full run, and this is reported as a result about the baseline.
- **The rule.** Each pair is compared over its **common prefix**: the ticks before the earlier of its two arms' extinctions, or the whole run if neither arm goes extinct. C, U and the channel check G4 are computed over the same ticks for both arms of a pair.
- **Retention.** A pair whose common prefix is shorter than one segment (20,160 ticks) is excluded from the primary tests and listed. The primary requires at least 24 of 32 pairs retained (at ceilings 90 and 360 the same retention rule applies to the sensitivity tests). Fewer than 24 retained pairs makes the study void, not null.
- **Validity.** The mirror, the noise and the positive control (§6) do not depend on extinction, and G3 uses all 32 pairs.

## 5. Seeds, arms and length

- **Seeds.** Population 71001 + p; Amelia 71101 + p; p = 0 to 31. Amelia's generator `random.Random(A + 500)` draws Y_0 and the re-seats. The noise symbol uses `random.Random(A + 900)`, the positive control `random.Random(A + 700)`, and the scramble of U `random.Random(A + 800)`, each arm's scramble over its own recorded stream.
- **Arms with a population.** At each ceiling C ∈ {90, 180, 360}: the live arm (fed) and the monologue arm (not fed). The cue is X_t in both.
- **Controls without a population.** The mirror: X_t is Amelia's modal zone over her last 24 ticks, ties to the lowest zone. The noise: X_t uniform on 0 to 9. The positive control: Amelia on her neutral path (no cue), with a symbol that answers her next zone with probability 0.1 and is otherwise uniform. The positive control is the check that U has the right sign.
- **Length.** 120,960 ticks per arm (six segments of 20,160). Results are reported per segment for the primary ceiling, for pairs that reach the segment.

## 6. Measures (fixed here)

- **C (forward gain).** The run-2 predictor, `runb_lib.directional_gain`, unchanged. Target: the population's zone X_t, over the common prefix. Partner: Amelia's zones with times t − ½, so that Y_s for s ≤ t is used. Own past: X_s for s < t. The gain g0 is in bits per tick, own-only loss minus joint loss, over the windows 4, 8 and 24. The surrogates are 20 circular shifts of Amelia's stream. C = g0 − mean(g_s). Flagged if g0 > max(g_s); the null rate is 1/21.
- **U (reading statistic).** On the live and monologue arms, with the exact distribution at each tick under the cue, from the recorded pre-cue row (the algebra of `predict_transitions`, checked by G2):

  U = mean over kept ticks of [p_t(Y_{t+1} | cue X_t) − p_t(Y_{t+1} | cue X^s_t)],

  where X^s is the arm's own stream permuted within windows of 24 ticks. Kept ticks: the landing was not a re-seat, the cue was sent, and the transition did not fall back. U is above zero when Amelia's transitions favour the live symbols over the scrambled copy.
- **Reported.** U of the mirror, the noise and the positive control. The class per retained pair: "attending other" if the live arm's C is flagged; "us (echo)" if it is not and the mirror is flagged; "indifferent" otherwise. Excluded pairs are listed.

## 7. Primary tests, codes and decision (fixed)

- **Primary 1.** C_live − C_monologue over the retained pairs at ceiling 180: one-sided t-test (df n − 1), above zero.
- **Primary 2.** U_live − U_monologue over the same pairs: one-sided t-test above zero.
- **Holm** across the two at alpha 0.05.
- **Sensitivity.** Ceilings 90 and 360: the same two tests, reported, neither corrected nor primary.
- **Codes.** I4 if primary 1 passes after Holm and all validity gates pass. I5 if primary 2 also passes. Never above I5. The study is void if a gate fails or fewer than 24 pairs are retained.

## 8. Gates (a failed gate makes the study void, not null)

- **G0 bookkeeping.** In every population run: one action per tick; one field harvest per tick; births minus deaths equal the change in the living count from tick 2.
- **G1 determinism.** Pair 0 at ceiling 180 (live) is run twice from the same seeds: the X, Y, NEXT and FLAG streams and the statistics are identical.
- **G2 the cue acts.** On 2,000 ticks sampled from pair 0's live run, the mean total-variation distance between p(· | cue z at 0.35) and p(· | neutral) is above zero, and the closed form used for U equals the module's `predict_transitions` to within 10⁻⁶.
- **G3 validity.** The mirror is flagged in at least 28 of 32 pairs. The noise is flagged in at most 3 of 32. The positive control's U is above zero (one-sided p < 0.05).
- **G4 the channel.** On the retained pairs at ceiling 180, live minus monologue stock at the zones Amelia visits, over the last 1,000 ticks of the common prefix, is above zero (one-sided p < 0.05).

## 9. Decisions

- **D1 (run 10b).** Step B runs only if run 10b's primary passes. The code refuses otherwise (`run10b_b.json`, `primary_pass`). If it does not pass, the zone route is closed and Step B stops at the zone channel, as `SPEC_STEP_B.md` §6 D1 states.
- **D2 (registration and environment).** Actions, with the pinned environment of GOAL-RESPONSE-2: Python 3.8, numpy 1.24.4, torch 1.8.1 (CPU), from `download.pytorch.org`. Sealed before the run, with RFC 3161.
- **D3 (the Warp).** §3. **For the operator to confirm.**
- **D4 (the feed dose).** DOSE = 0.015 per tick per channel. The rule (`probe_dose_look.py`): the largest candidate dose whose refused share is at most 5%. At 0.03 the refused share is 24%; at 0.015 it is 3%. The operator confirmed the rule.
- **D5 (the QUATERMASS benchmark).** No comparison with any historical figure, as `SPEC_STEP_B.md` §6 D5 defaults. **For the operator to confirm.**
- **Ceiling.** 90, 180 and 360, with 180 as the primary. The operator decided this.

## 10. Environment and run order

1. Commit this document, the driver and the workflow. Seal (`seal.stepb.trigger`).
2. Development pilot on Actions in the pinned environment (`pilot.stepb.trigger`): a short run of the same code, which writes artifacts only and no result. Its purpose is to check that the code runs under Python 3.8 and torch 1.8.1.
3. Run (`run.stepb.trigger`) only after run 10b's result is on the branch and its primary has passed. The workflow runs the determinism gates (`determinism_stepb.json`), then the test (`run_stepb.json`).

## 11. Amendments

- A1(a) is withdrawn (§3). A1(b) stands: U is the difference of the live and monologue statistics. A1(c) stands.
- A2 to A4 of `SPEC_STEP_B.md` stand as written.
- A5 is this registration. It records D1, D2, D4, the ceiling, and the rules of §3 and §4 once the operator has confirmed them.
