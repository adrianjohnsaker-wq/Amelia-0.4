# GOAL-RESPONSE-3: a partner of a different kind, verified two-way, with prediction of its next response improved and the matched linguistic comparison kept

Design draft, version 1, 30 November 2026. **Not registered.** Nothing here has been run as a study. The one development look (section 9) enters no result. This draft builds on the sealed GOAL-RESPONSE-2 result (branch `goal-response-2-20261128` of Amelia-0.4, `experiments/goal_response_20261128/result/`). The component under test is unchanged: the 0.4 Python tensor Numogram at commit `60bc57d`.

## 0. The aim, stated first

The study asks whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and interpreted as possible other minds. Each measure below answers one of three parts of that sentence:

- **Encountered.** The partner is verified to respond to the interface, and the interface's reading of it differs from its reading of delayed, shuffled, uncued, yoked and content-scrambled partners.
- **Acquire enough organisation.** The interface comes to predict the partner's next response. The prediction must come from exchange with the partner and not from a structure the interface already shares with it. Its distance from the partner's own ceiling is measured.
- **Interpreted as possible other minds.** The partner's private stance toward the interface is read. The language layer then renders that reading, and its rendering is compared, matched and blind, with renderings of controls and of a language-only path.

GOAL-RESPONSE-2 met the first part. It met the third in its stance reading, but its linguistic stage never ran. Its second part was met mostly through a shared structure, so it is the part this study is built to test properly.

## 1. What GOAL-RESPONSE-2 established, and why the next source must be of a different kind

All figures are from the sealed primary result: 48 episodes of 24 steps, the Warp absorbing.

- **Prediction.** The field reader scored 1.988 bits a step against 2.677 for habit and 3.322 for uniform. Of its 0.689-bit advantage over habit, **0.658 came from the structure-only reader**, which knows only the Numogram's gates. Reading the partner's stance added 0.031 bits a step [0.015, 0.048].
- **Why.** The partner was a second 0.4 Numogram. The interface already has its partner's gates, so most of what it predicted was knowledge of itself. Against that kind of partner, the study cannot separate acquiring organisation from recognising a familiar form.
- **Stance.** The stance was read at 0.604 against a chance level of 0.25 (the reader of the symbols managed 0.667). The live partner exceeded yoked (+0.333) and no-signal (+0.312). The code was I5 within the I5 cap, built other.
- **Transduction.** The partner's zone was an exit of the interface's zone in only 46.9% of steps. Reading through the interface's field lost 0.772 bits a step compared with reading the symbols directly. This is the main headroom for better prediction.
- **Ceiling.** The reader of the symbols came within 0.064 bits of the partner's own virtual distribution.
- **Verification gap.** In the sealed run, the pooled information that the cue adds to the partner was not above its surrogates (−0.0008 bits). It was above them only for *complement* (+0.110) and *avoid* (+0.094). *Attend* gave +0.0005, although development had given +0.04. The two-way claim rested on the contrast measures, not on the per-stance verification.
- **Change.** In the switch block, 10 of 12 episodes never recovered after the unannounced stance change.
- **Language layer.** It has not run. Both attempts stopped at the first call with HTTP 401: run of 29 November, and run of 30 November at 06:31. The repository secret is present and well formed (108 characters, `sk-ant` prefix, no whitespace or quotes), and the provider still refuses it. That points to the key itself: revoked, from another organisation or workspace, or on an account without credit. Its formatting is not the problem.

## 2. The partner: a gap-junction tissue (T)

**What it is.** It is a ring of ten cells, each linked to its first and second neighbours by gap junctions, with conductances drawn per seed. Each cell has a membrane voltage. That voltage leaks toward a private resting prepattern, is coupled through the junctions, and carries noise. The prepattern drifts slowly toward the voltages actually reached, so the tissue keeps what has reached it. Its response at each step is the most depolarised cell (0 to 9) after eight substeps. It has continuous state, no gates, no zones, no Numogram code and no shared learning rule. It runs in a separate operating-system process, like `source_lineage.py`.

**Why this kind.** It is the case Adrian has given as analogous to the Numogram's processing of information: ion-channel and gap-junction communication between cells. It is also Levin's bioelectric case, in which a tissue holds a pattern and restores it. It differs from the interface in implementation, in state space and in dynamics. The interface's self-knowledge should therefore give it nothing, and that is measured (section 4).

**The private goal is the stance, kept from GOAL-RESPONSE-2** so that the public question bank, the options indexed by stance, and the language-layer prompts are identical across the two studies:

- *attend*: the interface's zone `z` depolarises cell `z`.
- *complement*: it depolarises cell `9 − z`.
- *avoid*: it hyperpolarises cell `z`.
- *indifferent*: no injection (the monologue partner).

The stance is drawn in the partner's process and committed by SHA-256 before any cue.

**Strength matched by effect, not by parameter.** The injection current is fitted on training episodes so that the information the cue adds to the tissue's response equals the development value of the GOAL-RESPONSE-2 partner at κ_B = 1.0 (0.04 to 0.12 bits by stance). If the comparison between the two partners were made at different strengths, it would measure dose, not the kind of partner. The development look used a deliberately strong current and is not this value.

## 3. Verification of two-way exchange, strengthened (void if it fails, never null)

These checks run on training episodes before any test episode:

- **V1. Determinism and provenance.** Code pinned by hash. The same seeds and history give the same path.
- **V2. Exact intervention at every step.** The tissue's state and noise draw are saved, and the step is run twice: with the cue and without it. The voltage difference is the effect. It must be above zero for each cued stance, reported per stance. Unlike GOAL-RESPONSE-2's pooled surrogate measure, it cannot be diluted by an uninformative stance.
- **V3. Goal-bearing.** With the cue held fixed, the response distribution differs by stance, above a shuffled-stance surrogate, per stance pair.
- **V4. Closed loop.** The information between the tissue's response and the interface's next zone is above its surrogates, per stance.
- **V5. Isolation.** The pilot's checks, unchanged: whitelist, no raw symbol, commitments, lock before reveal.

The sampled per-stance information measure is also reported in the sealed run, as in GOAL-RESPONSE-2. If V2 and that measure disagree for a stance, as they did for *attend* in GOAL-RESPONSE-2, the disagreement is reported and the stance is named.

## 4. Prediction of the next response, improved (the primary measure)

The score is mean log-loss in bits over steps 2 to 24. The ceiling is the tissue's own next-response distribution from its saved state, estimated from 512 noise draws per step. All readers and their constants are fixed on training episodes before any test episode.

| Reader | What it is | Its role |
|---|---|---|
| R-uniform, R-habit | As in GOAL-RESPONSE-2 | Floors |
| R-GR2 | GOAL-RESPONSE-2's field reader, unchanged | The baseline to improve on |
| **R-familiar** | A reader that assumes the partner is a Numogram: GOAL-RESPONSE-2's structure-only reader | The familiar-form control. It measures how much prediction self-knowledge gives against a partner of a different kind (expected near habit, but measured) |
| **R-acquire** | An online learner of the partner with no structure assumed: a forgetting variable-order context model over (cue, response) pairs, carried across episodes within a block | Organisation acquired from exchange alone |
| **R-mix** | A Bayesian mixture over stance-conditioned tables and R-acquire, with a change hazard fitted on training | The improved reader. It aims at GOAL-RESPONSE-2's two losses: stance reading added only 0.031 bits, and 10 of 12 switch episodes never recovered |
| R-symbols | The same as R-mix, reading the tissue's symbols directly | The ceiling for any reader of the symbols |

**Primary contrasts, each with a 95% episode-cluster bootstrap interval:**

- R-mix minus R-GR2: the improvement.
- R-mix minus R-familiar: organisation acquired beyond recognition of a familiar form. This is the core-aim contrast.
- R-acquire's loss in the first and last thirds of each block: whether organisation accumulates.
- R-mix minus R-symbols: what the interface's gates lose.
- R-symbols minus the ceiling: organisation not yet acquired.
- The field reader on the live partner minus the same reader fed each control arm.

**Transduction, as a declared secondary arm.** In GOAL-RESPONSE-2 the interface perceived its partner along its own gates in only 47% of steps. Arm G keeps the Numogram untouched and changes only the coupling. The tissue's response is delivered as a bias over the interface's *currently available* exits, through a fixed public map: the exit nearest to the response on the ring of ten, with ties broken toward the syzygy. Every step then carries the response. Arm G's cost and gain are both measured against the primary encoder, whose transduction efficiency is reported as before. The primary encoder stays as GOAL-RESPONSE-2 had it, so that the two studies remain comparable.

## 5. Encountering: arms and controls (carried over)

The arms are L, C, U, Y, D, S, W and N, defined as in GOAL-RESPONSE-2 and run on the same seeds. Per block there are also mirror and noise episodes, with S0 and Z as the validity pair. The two-way gain (the codebook's C) is computed against D, S, U and W. The codes are as registered before: **cap I5, built other**. No threshold is set. The study reports either "a difference the study can see", or "no difference the study can see, and it could have seen one of at least [half-width]".

## 6. Interpreting: the matched linguistic comparison, kept and extended

- **Unchanged.** The same public bank (`bank.json`) and the same options indexed by stance. Prompts are built only from a reader's choice, with identical wording across conditions, in a precommitted order. There are no retries, and the stage stops on the first provider error. All responses and masked pairs are saved for blind review of coherence, informativeness and unsupported additions.
- **Conditions per case.** L (the reader on the live tissue), Y (yoked), and LO (language-only: the stance decoded directly from the symbols).
- **Matched across partners, which is new.** The bank and options are the same in both studies. The language layer's accuracy and the reviewers' scores can therefore be compared between the Numogram partner (GOAL-RESPONSE-2, whose sealed prompts can still be run) and the tissue (GOAL-RESPONSE-3). That comparison asks whether the interpretation follows the kind of other, or only the reader's choice.
- **Order.** First, a single call to check the key, made only on your word. Then GOAL-RESPONSE-2's sealed relay. Then GOAL-RESPONSE-3's relay after its result.
- **Model.** The relay asked for `claude-sonnet-5`. That identifier should be replaced with a current model identifier (for example `claude-sonnet-5-5`) before the next attempt. A wrong identifier would not by itself give a 401, so the key still needs replacing.

## 7. Descriptive layers (gating nothing)

These are kept from GOAL-RESPONSE-2:

- The spiral (revisit drift of the interface's rows, by arm and stance).
- First passage into the Warp, and the re-seating arm.
- The three syntheses as declared layers. In the second, the tissue's virtual against its realised response replaces the partner Numogram's.
- The 45-lemur histogram of the interface's path, by stance.

One layer is new: the tissue's own prepattern drift per stance, which shows what the exchange leaves in the partner.

## 8. What this study does not claim

It does not claim that the tissue is a mind, that a stance is a goal in any sense beyond the one defined here, that the relay understands anything, or anything about the Outside. Every code reads "built other". An unknown-source or live-tablet claim still needs the separately verified source path stated in the first pilot.

## 9. Development look (unregistered; enters no result)

`tissue_look.py`: 400 episodes per stance, 24 steps, cue drawn uniformly (open loop), a deliberately strong injection of 1.5, no interface.

| Stance | V2: mean voltage change from the cue | Information the cue adds to the response (bits, corrected) | Above every surrogate |
|---|---|---|---|
| attend | 0.854 | +0.578 | yes |
| complement | 0.854 | +0.546 | yes |
| avoid | 0.854 | +0.118 | yes |
| indifferent | 0.000 | −0.001 | no |

The stance was read from (cue, response) pairs by a table learned on 300 episodes and tested on 100 held-out episodes: 0.637 after 6 pairs, 0.782 after 12 and 0.882 after 24 (chance 0.25).

What this shows: at this strength the tissue is two-way and goal-bearing, and its stance is readable from the symbols. What it does not show: anything about the interface, the closed loop, or the matched strength. At the matched strength the effects will be much smaller, as they should be. *Avoid* is the weakest stance here, whereas it was the best-read stance in GOAL-RESPONSE-2, so the two kinds of partner differ in which stance they make visible.

## 10. Decisions for you (the default is what I will do if you say nothing)

1. **The partner.** The gap-junction tissue (T). Alternatives: the Cybergothic population (R3, already in the repository; its probe effect is verified, but its goal-bearing observable was not found: match +0.351 against non-match +0.356), or you as a human partner (the strongest case of another mind, but blinding is hard because you know the design). *Default: T.*
2. **Matched strength.** The tissue's cue information matched to GOAL-RESPONSE-2's partner at κ_B = 1.0. *Default: yes.*
3. **Readers.** R-familiar, R-acquire and R-mix added. R-mix minus R-familiar is the core-aim contrast, and R-mix minus R-GR2 is the improvement. *Default: yes.*
4. **Arm G** (the coupling delivered over the interface's available exits) as a declared secondary arm. *Default: yes, secondary.*
5. **The language layer.** A new provider key put in the repository secret by you. I never see it. Then one key-check call, GOAL-RESPONSE-2's sealed relay, and GOAL-RESPONSE-3's relay. Model identifier updated. Reviewer: a fresh Claude instance given only the masked pairs, and you if you want. *Default: not run until you say so.*
6. **The branch.** `goal-response-3-20261130` in Amelia-0.4, with the same Actions pipeline and pinned environment (Python 3.8, torch 1.8.1+cpu). *Default: not created until you say yes.*
