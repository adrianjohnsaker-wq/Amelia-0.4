# CYBERANIMA-1, step B (draft): does Amelia read a built population as an attending other?

**Status: DRAFT, NOT REGISTERED.** Written before any step-B pilot. No step-B run has been made. Any later change is a dated amendment, committed and kept. Not registered with the operator.

## 1. What is asked, in the programme's terms

Each concept below is given a mechanism in the build and a measure that could count against it. The measures are the only things that enter a result.

| Concept | Mechanism in the build | Measure | What would count against it |
|---|---|---|---|
| **Attending other**: a flow that bends toward mine. In Deleuze and Guattari's terms, a connection that captures a line. | Amelia's visit deposits into the population's field at her zone (§2). That changes the population's later choices. | Forward gain C: the population's next zone predicted from Amelia's past beyond its own, corrected by surrogates (§4). | C is no higher with the feed on (live) than with it off (monologue). |
| **Taking up without overcoding**: the other's symbol enters my exits, not only the noise in my tensors. | Amelia's cue: a bias of +0.35 on the exit toward the population's current zone (§2). | U: her realized transitions favour the live symbol over a scrambled copy with the same spectrum (§4). | U is not above zero, or the scrambled copy does as well as the live one. |
| **Expenditure** (Bataille): a visit spends energy into another's field, and nothing returns by rule. | The deposit at Amelia's zone each tick, of ε per channel, capped at 2.5 as in run 4 (§2). | Whether the population's return to that zone (its attention) exceeds the monologue's. | The return is the same with and without the expenditure. |
| **Circuit**: the loop has no origin. | Closed tick order: population acts, then Amelia moves on its symbol, then the feed reaches the population (§2). | Both halves measured on the same run. Neither is read alone. | Not applicable. |
| **Built other** (the cybergothic charter): the population is a digit-string engine. | Nothing in the build refers outside the engine. | Every result is reported as "built other", with no claim about an Outside. | Not applicable. |

## 2. The mechanism

**Amelia (A).** The 0.4 Numogram, `Numogram.TensorBasedNumogramSystem(seed, dimension=3)`, unchanged, with one transition per tick. Her cue is the population's zone X_t, sent as a zone bias of κ_A = 0.35 on the exit toward X_t, in the field schema `amelia-p3.10-input-field-v1` (QUATERMASS's strength). A cue that would remove every exit is not sent; this is the rule of the GR-2 development code. Amelia's visit at each tick is her zone Y_{t+1}.

**Population (P).** The run-2 engine (`runb_engine.ActingWorld`, a `DigitWorld`). It is advanced one action per tick by a single-step driver. That driver is not yet built; pilot item P2 checks that the number of ticks equals the number of action events exactly.

**The channel (feed).** After each tick, Amelia's new zone Y_{t+1} receives a deposit into P's field: `field[Y][c] = min(2.5, field[Y][c] + ε)` for each channel c, with ε = 0.12 (the engine's intake quantum). Dose is a pilot item only (P1, P4). The cap of 2.5 is the engine's nourishment cap, as in run 4.

**The symbol.** X_t is the zone of P's acting agent at tick t. This is DESIGN decision 2. Section 6, D1, explains why the base engine cannot show a feed effect in this symbol.

**Tick order (fixed).**
1. P takes one action. Its zone is X_t.
2. Amelia transitions from Y_t to Y_{t+1}, with cue bias(X_t).
3. The feed deposits at Y_{t+1} into P's field.

P's action at tick t+1 therefore sees Amelia's zone through the field, and Amelia's transition at tick t sees P's action at tick t. No value is read from the future.

## 3. Arms, starts and length

| Arm | P | Amelia's cue | Feed from Amelia to P |
|---|---|---|---|
| **live** | The engine, fed by Amelia | X_t, live | Yes |
| **monologue** | The engine, not fed | X_t, its own emission | No |
| **mirror** | Replaced: X_t is Amelia's modal zone over her last 24 ticks | X_t | Not applicable |
| **noise** | Replaced: X_t uniform on 0 to 9 | X_t | Not applicable |

- **Starts.** 32 pairs, the seed for P in 71001 to 71032 and for A in 71101 to 71132. Y_0 is drawn uniformly from the Time-Circuit zones (1, 2, 4, 5, 7, 8) by a pair-seeded generator, as in the GR-2 development code. These are this draft's own starts. QUATERMASS's start states are not in the repository (§6, D5).
- **Length.** 120,960 ticks per pair (6 × 20,160, the QUATERMASS-sized length). Results are also reported in six segments of 20,160 ticks, to show stability.
- **Warp.** If Amelia enters the Warp {3, 6} and stays there, the statistics see only the stretch before entry. The GR-2 design states that the Warp is absorbing in this topology (3 exits to 3 or 6; 6 exits only to 3). P2 checks this claim. The primary uses pre-Warp ticks, as GR-2 did, and reports the share of ticks after entry. The re-seating rule of GR-2 (`rebirth`) is a sensitivity analysis (§6, D3).

## 4. Measures (fixed here)

**Forward gain C (the population attends to Amelia).** The run-2 predictor (`runb_lib.py`). Target: P's zone X_t. Partner: Amelia's zones Y_s for s ≤ t, which is her zone at the population's action. Own past: X_s for s < t. The gain g0 is in bits per tick, own-only loss minus joint loss, over the windows 4, 8 and 24. Surrogates: 20 circular shifts of Amelia's stream. The corrected gain is C = g0 − mean(g_s). The flag is set if g0 > max(g_s). The null rate is 1/21.

**Reading U (Amelia takes up the population's content).** Computed on the live arm only, exactly. Let Y_t and Y_{t+1} be Amelia's zones, and let X^s be P's live emission permuted within windows of 24 ticks, so that it keeps the window's spectrum and loses its order. Then

U = mean over ticks of [ p_t(Y_{t+1} | cue bias(X_t)) − p_t(Y_{t+1} | cue bias(X^s_t)) ],

where p_t is the exact transition distribution at Amelia's state before tick t. The distribution under each cue is computed from the recorded pre-cue row of that tick, using the algebra of `predict_transitions`. P2 checks that algebra against the module itself. U above zero means Amelia's transitions favour the live symbols over a scrambled copy of them.

**Primary tests (both one-sided, Holm across the two).**
1. Contrast: C_live − C_monologue over the 32 pairs, one-sided t-test above zero. This is the primary, not the class count. QUATERMASS's own design records that its class flagged the monologue as an attending other in 30 of 32 pairs, while its gain was 0.0002 against the live partner's 0.0398. The contrast carries the claim, not the class.
2. U above zero in the live arm, over the 32 pairs.

**Class (reported, not primary).** Per pair, attending other if C is flagged. Us if the mirror-style echo is flagged. Indifferent otherwise.

**Codes (as in DESIGN.md, reported as "built other").** I4 if primary 1 passes and the validity gates pass. I5 if primary 2 also passes. Never above I5.

## 5. Gates (a failed gate makes the study void, not null)

- **G0 bookkeeping.** The single-step driver's tick count equals the engine's action events exactly. The population's bookkeeping identity holds from interval 2, as in run 6.
- **G1 determinism.** A pair run twice from the same seeds gives identical X and Y streams.
- **G2 the cue acts.** The total-variation distance between p(· | cue z at κ_A) and p(· | neutral) is above zero over the visited states. Its size is reported.
- **G3 validity.** The mirror is flagged in at least 28 of 32 pairs. The noise is flagged in at most 3 of 32 (the null rate predicts 1.5). The positive control (P1) reads positive.
- **G4 the channel.** Live and monologue differ in P's field stock at the zones Amelia visits. This is checked on the engine, not assumed.

## 6. Decisions the operator must make

These change what the study can show. None is made by this draft.

- **D1, the symbol and the engine (the most important).** In the base engine a zone's movement weight is 1 + 0.2 × zone number, independent of the field (`legacy_engine.py`, movement lines 560 to 580, as read earlier in this programme). A feed therefore cannot change where a base-engine agent goes. It can act only through the focus choices and their stock thresholds. So a zero forward gain in the base engine's zone stream is **expected by construction**, and it says nothing about Amelia. Run 10 tests the variant in which movement weight is the destination's total stock, `1 + 0.2 * sum(self.field[to])`. The use of this draft depends on run 10. If run 10's primary passes, the step runs on the variant, named as a variant, as a built other. If it does not, the zone symbol cannot carry an answer to the feed, and the step stops at the indifferent population for the zone channel. The alternative is the focus symbol, where runs 4 to 8 found the answer. Focus has three values, so it needs a bridge into Amelia's ten zones. That bridge is a new decision and is not made here.
- **D2, registration and environment.** Nothing here is registered. A registered run would go to GitHub Actions on the pinned environment of GR-2 (Python 3.8, torch 1.8.1+cpu, numpy 1.24.4). This container has Python 3.13 and torch 2.15 (or whatever is installed), which draw different random streams. Local numbers are development only.
- **D3, the Warp.** Primary on pre-Warp ticks (as GR-2), with the `rebirth` re-seating as sensitivity? Or re-seating as the primary?
- **D4, the feed dose.** ε = 0.12 is the default (the engine's intake quantum). A dose sweep is a pilot item. The chosen dose is set by the pilot's power look, not by any result.
- **D5, the QUATERMASS benchmark.** Not available as code. The repositories do not contain QUATERMASS v2's predictor, and `experiments/MOTOR_GAP_ANALYSIS.md` lists its figures as unverified. Its counts also differ across documents: 31 of 32 (`SPEC_RUN_B.md` §1), 30 of 32 (the header of `analyse_zcheck.ts`), and 24 of 32 (the GR-2 registration, "QUATERMASS's 24 of 32"). This draft therefore makes no comparison with any of them. The operator should say which, if any, is the historical result.

## 7. Pilot (development only; no result enters a study)

- **P1, Amelia's side.** `probe_step_b_a.py`. Three checks. (a) The cue's exact effect at κ = 0.35 and 1.0 over visited states (G2). (b) The reading statistic U on two controls: a positive control whose symbol answers Amelia's next zone with probability q, which must read positive; and a negative control whose symbol is independent of her, which must read zero. (c) The speed of one transition with a cue.
- **P2, the lockstep plumbing.** A single-step driver for the engine (one action per tick), with the tick–action equality (G0), the speed in ticks per second, and the time to Warp entry for Amelia in each arm. Also checks the Warp's absorbing claim against the topology mask.
- **P3, the base-engine check (D1).** The live and monologue zone streams of P over 2,000 ticks, several seeds. The prediction is no difference in zone stream, because the zone is blind to the field. This prediction is to be checked, not assumed.
- **P4, the forward predictor.** The run-2 predictor's positive control on a stream of the step-B shape, and the feed-dose look (D4).

## 8. Stop rules

No step-B run is made until all of the following hold: (a) run 10's result is in and D1 is decided; (b) D2 to D5 are answered or given defaults by the operator in writing; (c) this SPEC is committed, changed only by dated amendment; (d) the operator has registered the study, if it is to be registered.

## 9. Amendment A1 (draft; 2 December 2026; made before any step-B run)

The probes changed two things in the draft. Both are recorded here before any run.

**(a) The Warp is entered almost at once, so re-seating becomes the default for D3.** `probe_warp_entry.json`: for 32 starts (seeds 71101 to 71132) with no cue, the first entry into {3, 6} came at a median of 11 ticks (min 2, max 70). With a uniform random cue at κ 0.35 it came at a median of 13.5 ticks (max 58). The Warp is absorbing (`probe_step_b_a.json`, `warp_reach`). A 120,960-tick pair without re-seating would therefore have at most about 70 usable ticks, and the draft's pre-Warp primary could not carry a study. **Default for D3: Amelia is re-seated on Warp entry,** as GR-2's declared rule does (`rebirth` in `lineage_pair.py`): a Time-Circuit zone drawn by the pair's generator, tensors and memory kept, the event logged and its count reported. Ticks within 24 ticks after a re-seat are excluded from both arms' statistics, identically. A sensitivity analysis uses 24-tick episodes from fresh Time-Circuit starts. The operator confirms or changes this default.

**(b) The reading statistic U is kept, with a stated null and a stated confound.** The within-run counterfactual has an expectation of about Σ_y Var_X p(y | X), which for a cue of effect δ on the cued zone is about 0.9 δ². This is an estimate from the cue's size, not a measured value. With δ = 0.0057 at κ 0.35 (G2), it is about 3 × 10⁻⁵. The controls in `probe_step_b_a.json` agree in sign and size: a symbol independent of Amelia reads −0.00007 ± 0.00013 (and, in the q = 0 control, +0.00021 ± 0.00013); a symbol that answers her next zone with probability 0.1 reads +0.00270 ± 0.00016. The statistic therefore separates content from no content at this scale. Its confound is that alignment with Amelia's own zones, from persistence or from a population that echoes her, can raise U without any uptake of content. **Primary test 2 in section 4 becomes U_live − U_monologue,** one-sided above zero over 32 pairs. The monologue, a population with no coupling to Amelia, is the baseline. U_mirror is reported as the echo check.

**(c) What is withdrawn.** The draft's statement that U shows Amelia "carries the population's content" was made without its null and without the monologue baseline. Section 4 is otherwise unchanged. The population's symbol and engine (D1) remain undecided until run 10 reports.

## 10. Amendment A2 (development look, made before any step-B run)

Check P3 (`probe_base_zone_feed.py`, `probe_base_zone_feed.json`) was run on 32 pairs (seeds 72001 to 72032; 1,000 intervals; after each interval a feed of +0.12 per channel, capped at 2.5, at a pair-seeded Time-Circuit zone, against a monologue arm with the same seeds and labels and no feed). The zone share of the next interval's actions in the fed zone, live minus monologue, is **−0.00011 ± 0.00079** (t −0.14). That rules out an effect larger than about ±0.0016 on a share of about 0.075. D1's prediction holds at this resolution: in the base engine the feed does not reach the zone stream. The crude focus-share measure in the same probe detects nothing (channel 0: −0.014 ± 0.011; channel 1: +0.003 ± 0.008; channel 2: +0.011 ± 0.007). It is not the run-4 focus-following measure and is not a test of the channel. The first 8-pair look gave −0.0018 ± 0.0011, which the 32-pair look does not confirm.

So the base engine's zone symbol cannot carry a feed answer at any detectable size. A zone-level answer exists only in the variant (run 10) or must be read from focus (D1 options). Nothing in this amendment is a study result.

## 11. Amendment A3 (development looks at the step-B rate; made before any step-B run)

A2's dose was one deposit per interval. The step-B lockstep deposits on every tick, about 25 times as much, so A2 is extended to that rate. Three looks, all development only.

- **P3b, the zone test at the step-B rate** (`probe_feedrate_zone.py`, `probe_feedrate_zone.json`; 16 pairs; 20,000 ticks; a deposit after every tick at a pair-seeded Time-Circuit zone, independent of the population). The within-arm fed-zone match difference-in-differences, live minus monologue, is **−0.00026 ± 0.00074** (t −0.36). The zone-specific effect is therefore not detectable at the step-B rate either, and D1's prediction holds for that measure. The share of actions in the Time-Circuit zones is lower in the live arm, **−0.011 ± 0.006** (t −1.8): not significant, opposite in sign to a fed-zone effect, and most likely a composition shift, since the live arm holds 32 to 179 agents at the end of the run against 0 to 66 in the monologue. Any between-arm zone-share comparison is confounded by population size, so the within-arm design is the one to use.
- **P2, the single-step driver** (`probe_single_step.py`, `probe_single_step.json`; 2 pairs, 20,000 ticks, live and monologue). G0 passes in all four worlds: one action and one field harvest per tick, and births minus deaths equal the change in living count from tick 2 on. Speed is 3,900 to 4,900 ticks per second, so 120,960 ticks take roughly 25 to 30 seconds per arm. Re-seating happens on 1,158 to 1,277 of 20,000 ticks, about one tick in 16, as the Warp's absorbing topology predicts.
- **Saturation.** At the step-B dose the feed holds the visited zones at the engine's cap: the mean stock over the last 1,000 ticks is 2.44 to 2.47 against a cap of 2.5, where the monologue has 0.08 and 0.80. The population's living count is 14 to 38 in the monologue and 178 to 179 in the live arm. So ε = 0.12 per tick is a saturating dose, and every deposit beyond the cap is refused. That refused surplus is the same quantity as the cap refusals that run 9 counts. D4 (the dose) must therefore be settled by a dose look that reports saturation as well as the statistics; the pilot P4 includes doses of 0.12, 0.02 and 0.005 per tick, and a smaller dose is not excluded.

D1 is supported for the zone-specific measure at both the low and the step-B rates. The engine choice (variant or focus) stays open until run 10 reports. D4 is open. Nothing in this amendment is a study result.

## 12. Amendment A4 (correction of the base walk; made 2 December 2026, before any step-B run)

The mechanism given in §6, D1 is wrong for the engine the runs use. §6 said that the base engine's zone movement weight is 1 + 0.2 × zone number. That is the legacy engine's default, `weight_mode == "weighted"`. The digit worlds run with `weight_mode == "uniform"`, so the walk picks uniformly among the exits. It is blind to zone number and to stock alike. Flights out of the Warp use the resource proxy (`self.resources`), which the field does not touch.

- **What stands.** The base zone stream is field-blind by construction, as D1 concluded. The probes P3 and P3b measured the zone effect directly and found none (A2 and A3). Their conclusion does not depend on the wrong mechanism.
- **What is corrected.** The mechanism. The base walk is uniform, not weighted by zone number. The first run 10 variant patched the weighted branch, which these worlds never run, so its result is void (`SPEC_RUN10_A1.md`).
- **Consequence for D1.** The variant that tests whether form follows matter is run 10's, now patched on the uniform walk: exits weighted by destination stock. Its valid result decides the first branch of D1. The run is still in progress at the time of this amendment.

## 13. Amendment A5 (2 December 2026): the registration

The operator approved the registration in `SPEC_STEP_B_REG.md` on 2 December 2026 ("yes to all" to its five decisions). That document now governs the run: the shuffled-feed arm is the primary control, the monologue contrast is reported, the channel check is feed delivery rather than the stock at the visited zones, and the Warp and extinction rules are as §4 and §3 of that document state. This draft and its amendments A1 to A4 stand as its history; A1(a) is withdrawn.
