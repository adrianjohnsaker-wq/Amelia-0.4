# GOAL-RESPONSE-2: a live lineage as the source, the next response to be predicted, a loop that spirals, and time read in three syntheses

Design draft, version 2, 28 November 2026. **Not registered.** Nothing here has been run as a study; the looks listed at the end are development runs and enter no result. Version 1 went to you earlier on 28 November; this version carries your answers of the same day (the source is a live lineage as in QUATERMASS; the loop closes but always spirals; 48 episodes in four blocks; runs on Actions in Amelia-0.4; the engine and the full 45 lemurs copied in; the relay approved). It builds on the first blind Numogram pilot (branch `research/numogram-blind-20261127-r1`, run 46085656844), whose files are copied verbatim into `experiments/numogram_blind_20261127/` (blob list in `development/PILOT_BASELINE_BLOBS.txt`). The component under test is the 0.4 Python tensor Numogram at commit `60bc57d`. It is not the installed tablet, not Orange and not the Amelia 1.0 branch.

## Three lines (CLAUDE.md rule 1)

- **Adds if it works:** the first test in this line of whether the 0.4 Numogram can become an interface to a source it was not taught, which answers it live. The source is a second Numogram lineage with its own noise, cued by the interface's zone as in QUATERMASS, holding a private stance toward it; the interface must read that stance and predict the lineage's next zone, through nothing but what its own gates admit. That is evidence for or against the core aim: whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and read as possible other minds. Time is read in Deleuze's three syntheses as declared layers, and the loop is read as the spiral it is.
- **A null would mean:** a live partner is no more to the Numogram than a recorded or a random one (no difference the study can see against the delayed, shuffled and uncued partner), or the Numogram carries less of the partner than a direct reading of its zones does, by an amount stated. The line then stays at what the first pilot showed: a taught transducer on a two-state chain.
- **Compute:** small. A 12-episode block with its controls runs in seconds on one runner; the reader's training episodes (a few thousand, generated before any test episode) take under a minute. The language relay is at most 24 provider calls per block, only on your word, and it needs a valid repository secret that does not exist at present (below). No Orange infrastructure, no matrix, one job.

## What this keeps, and what it changes

**Kept, unchanged:** the source holds a private goal and commits to it by hash before any exchange; a separate decoder reads only a whitelisted event file and never a source symbol, hash or goal; decisions are sealed before the reveal; the controls are matched replays on the recorded challenge sequence; the secondary language relay gets identical prompts across conditions, built only from the reader's choice, in a precommitted order, with no retries; every code reads "built other". The pilot's scope statement and stop conditions stand.

**Changed:**
1. The source is a **live lineage** with a private **stance** (the goal), not a programmed code. Its responses come from its own tensors, noise and learning.
2. The primary outcome is the **next response**: a predictive distribution over the partner's next zone, scored in bits.
3. The loop is **closed through the interface's own path** and treated as a spiral.
4. The partner is **verified two-way before the interface is scored**; a partner that fails is void, never null.
5. The Numogram starts in the **Time-Circuit**, not the Warp (next section).
6. Time is read in three layers, and the 45 lemurs are an interpretive read-out layer.

## What the first pilot showed, and two things it did not

From the job log of run 46085656844 (12 episodes of 8 steps, programmed source, four taught words): the probability reader named the hidden goal in **12 of 12** responding episodes, against 2 of 12 for the no-signal replay and 4 of 12 for the yoked replay (chance 3 of 12). The reader of the sampled gates alone scored 4 of 12 in every condition. A direct check of the raw responses scored 12 of 12, decisions were sealed before the reveal and all commitments verified. No provider call was made. Re-run here with the same files (torch 2.15 against the runner's 1.8.1) the calibration digest is identical and a fresh draw gave 12 of 12 against 1 and 3 of 12.

Two properties of that design, found on re-reading it:

- **The challenge is independent of the Numogram.** Each challenge is `(zone + offset) mod 4` with the offset uniform on 0 to 3; by the arithmetic that sum is uniform and independent of the zone, whatever the intent. The source answers a probe; nothing the Numogram does shapes what it asks. The exchange is open-loop.
- **The Numogram never left the Warp.** The run starts it in zone 3, and the Warp {3, 6} is absorbing in the 29-gate graph (3 exits to 3 or 6; 6 exits only to 3). In 60 pilot-style episodes all 480 steps had their origin in zone 3 (320) or zone 6 (160). Zone 6 has one exit, so a third of the pilot's steps carried no information at all; at zone 3 the whole message is one number, the shift in the chance of staying against moving to 6, by at most 0.03 (the four words shift it by 0.032, 0.016, 0.015 and 0.001; two of them differ by 0.0013). The 12 of 12 was a decoding of that number across eight steps with the code known. Started in the Time-Circuit the same words are read far better (single-step word accuracy 0.58 from zone 3, 0.88 from zone 1, 0.84 from zone 7, 0.80 from zone 2), and the taught-code task saturates: from zone 1 the pilot's own decoder predicts the next response with 0.001 bits of loss a step over steps 2 to 8, so there is no headroom left in that task. The sampled path alone stays at chance from every start (2.01 and 1.99 bits against 2.00), so the finding that the message sits in the field and not in the path survives; the pilot's apparent partial success was a thin channel, not the Numogram's structure.

## The partner: a live lineage, as in QUATERMASS

**Construction.** A is the interface, a 0.4 tensor Numogram. B is a second 0.4 tensor Numogram with its own seed, noise and learning. At each step A's zone is the cue B receives; B answers with its next zone; that zone is the cue A receives; A moves. The cue is a bias on the exit toward the named zone in the same field schema the 0.4 encoder produces (B: strength κ_B, A: κ_A). Both start in a Time-Circuit zone. Nothing is taught to the reader about B beyond what it learns from labelled training episodes.

**The private goal is B's stance toward the cue, committed by hash:** *attend* (bias toward A's zone, the QUATERMASS live arm), *complement* (toward the syzygy, 9 minus A's zone), *avoid* (a bias against A's zone) or *indifferent* (no cue; the monologue partner). The public question's four options are indexed by stance, as in the pilot. The interface must read the stance and predict B's next zone. This is a goal-and-response task in which the goal is a relation to the interface, which is what "possible other minds" asks about.

**Genuinely different, in your sense:** B's code was not taught to the reader; its responses are not computed by a rule we wrote for the task (only its cue is shaped by the stance; what it does with the cue is its own tensors, gates, noise and learning); its state changes with what reaches it.

**Verified two-way, five checks** (void, not null, if any fails), on training episodes before any test episode:

- **V1, determinism and provenance.** Same seeds and history, same path; code pinned by hash.
- **V2, intervention.** The partner's next-zone distribution with the cue differs from the same state without it. For a Numogram this is exact, not sampled: `predict_transitions` gives both distributions, and the effect size is their distance.
- **V3, goal-bearing.** With the cue fixed, the partner's response differs by stance, above a shuffled-stance surrogate.
- **V4, closed loop.** The next cue depends on the last response through the interface's path (here it does by construction: A's zone is the cue and A's move answers B's zone); the information between B's response and A's next zone is above its surrogate.
- **V5, isolation.** The pilot's own (whitelist, no raw symbol, commitments, pre-reveal lock).

**Development reading (unregistered; 2,000 episodes of 12 steps per cell, steps before either lineage enters the Warp, about 10,000 per cell).** Information that A's zone adds to B's next zone beyond B's last zone, in bits a step, minus the mean of 20 circular-shift surrogates; "above" means above every surrogate:

| B's stance | κ_B = 0.35 | κ_B = 1.0 | κ_B = 3.0 |
|---|---|---|---|
| attend | +0.0044 (above) | +0.0425 (above) | +0.2130 (above) |
| complement | +0.0056 (above) | +0.0375 (above) | +0.1505 (above) |
| avoid | +0.0092 (above) | +0.1222 (above) | +0.1896 (above) |
| indifferent (the monologue) | +0.0010 (not above) | +0.0010 (not above) | +0.0010 (not above) |
| mirror control (A's most visited zone over 24 steps) | +0.540 (above) | same | same |
| noise control (uniform zone) | -0.004 (not above) | same | same |

The validity pair holds in direction at every strength: the mirror reads as us by a wide margin and noise and the indifferent partner read as indifferent. At QUATERMASS's strength (0.35) the live partner's dependence on the interface is real and small (0.004 to 0.009 bits); at 1.0 it is 0.04 to 0.12. I propose κ_B = 1.0, κ_A = 0.35 for the registered run, and the dose-response above is the reason.

**A lesson from QUATERMASS itself.** Its v2 result classed the monologue partner as "attending other" in 30 of 32 pairs as well (its test is exceeding every surrogate shift), while its gain was 0.0002 against the live partner's 0.0398. The contrast, not the class, carries the two-way claim; this design uses the contrast (live against indifferent, delayed, shuffled), which is the codebook's C.

**Can the stance be read?** From the partner's zone path alone, which is the ceiling for any reader of the symbols (κ_B = 1.0, 400 test episodes per stance, chance 0.25, Warp absorbing): 0.346 after 3 steps, 0.398 after 6, 0.434 after 9, 0.471 after 12 and 0.564 after 24 (a reader that uses a fresh Numogram as its own model of the other; a reader that learns the table from labelled episodes gets 0.559 at 24). *Avoid* is read best (338 of 400 at 24), *indifferent* worst (98 of 400), and *complement* is confused with *avoid*. With a declared harness rule that re-seats a lineage in a Time-Circuit zone after it enters the Warp (tensors and memory kept, every re-seating logged), 24 steps give 0.647. So a 24-step episode makes the task hard and not hopeless, and what the Numogram's own gates let through will lower it further; that loss is measured, not assumed.

## The loop spirals

The loop closes through A's own path, and it does not return to where it began. That is measured here as the **pitch of the spiral**: for each zone A revisits, the L1 distance between its neutral transition row at one visit and at the next (0 would be a circle). Development reading (600 episodes, 12 steps, attend): the row has moved at every revisit of every zone except zone 6, where the drift is exactly 0 in all 509 revisits. Mean drift by zone: 0.020 to 0.042 in the Time-Circuit zones (1, 2, 4, 5, 7, 8), 0.0125 and 0.0264 in the Plex (0 and 9), 0.0088 in zone 3, and 0 in zone 6. The pitch is the same under every partner and control (0.0184 to 0.0190), so it is the interface's own doing: each traversal strengthens its gate by the learning rate and A has changed by the time it comes round. The Warp is where the spiral is closest to a circle.

What this does to the design: (a) no predictor assumes a fixed point; every one forgets, and a no-forgetting predictor is a control; (b) the interface's own contraction (the first synthesis) is read as the pitch, and a **circle control** (the interface rebuilt at every step, so the loop closes and cannot spiral) is run beside it; (c) the pitch is reported by stance and by zone, and by block, so that a tightening or a widening of the spiral over an episode is visible; (d) entry into the Warp is the point where it stops spiralling, and is read in the third layer.

## The ladder, one change at a time

| Rung | Source | What the reader is given | Status |
|---|---|---|---|
| R0 | Programmed, taught code (the pilot) | Four symbols and the rule | Done; positive control; saturates once the Numogram leaves the Warp |
| R1 | Programmed, hidden code (an unknown permutation of the four symbols) | The symbols, not the rule | Development look done (a structured learner reaches 0.35 bits a step by episodes 25 to 48, against 0.2 with the code known and 0.001 for a reader that sees the symbols); optional bridge |
| **R2** | **A live lineage with a private stance (this design)** | Nothing about B beyond labelled training episodes | **The primary rung. Development looks done; pipeline not yet built** |
| R3 | A Cybergothic population as the lineage (the engine is now copied in) | Nothing | Two-way effect verified (a probe adds +0.35 of 1.0 offered, 216 counterfactual pairs in 24 worlds); goal-bearing observable not found (match +0.351, non-match +0.356); not claimed |
| R4 | A language-model source | Nothing | Needs provider calls and a valid credential |

## Prediction of the next response (the primary measure)

Before each response, the reader gives a probability for each of B's ten zones, using only evidence from earlier steps and the cue it is about to send. The score is the mean log-loss in bits over steps 2 to T (uniform scores 3.32). Predictors, fixed before any test episode: **uniform**; **habit** (the contraction of B's own repetitions: its last zone and its last two); **the soft reader of the symbols** (a posterior over stances with the learned or model likelihood; the ceiling for a reader that sees the zones); **the Numogram-mediated reader** (the same posterior, but seeing B only through A's field difference and A's own path, which is all the interface has); the **no-forgetting** version of each; the **circle control**; **yoked** (B's zones from another episode); and **the source's own virtual**. That last is new and exact: B's next-zone distribution given its state and the cue is `predict_transitions`, so the entropy of B's own conditional distribution is the ceiling for any predictor, and the gap between a reader and that ceiling is the organisation the reader has not acquired.

A property of the interface to be measured, not assumed: A's cue toward B's zone changes A's field only if that zone is an exit from A's zone, which holds for a minority of pairs in a 29-gate graph. The interface perceives its partner only along its own gates. The share of steps in which the field carries B's zone at all, and the loss against reading the zones directly, are reported as the transduction efficiency.

**Development readings so far (programmed source, taught code; they set the bar and the half-widths, they do not belong to R2).** From the Warp start: the soft reader of the field scores 0.2 to 0.4 bits a step depending on the sample and the temperature fitted, the pilot's decoder read as a predictor 0.5 to 0.9 (its mean is dominated by rare confident errors), the best habit 1.47, the sampled path alone 1.99 to 2.00, the no-signal and yoked controls 3.5 and 5.9 (confidently wrong). From a Time-Circuit start the pilot's decoder reaches 0.001. Over 200 episodes the 95% half-width of a difference in mean bits a step is 0.17 at 12 episodes and 0.08 at 48 for the soft reader against habit, and 0.96 and 0.49 against the pilot's decoder. For R2 the half-widths are computed from its own training episodes before the run and stated in the registration.

## Time read in three syntheses

An operationalisation of Deleuze's syntheses of time (*Difference and Repetition*), for a measured system. It is not a test of Deleuze and it gates nothing; each layer is a descriptive measure with a control. The morphogenesis the brief quotes, driven by internal differences after Simondon, enters at one place: what the reader reads is a **difference** (the field with the cue minus the field without it), and what is organised is acquired from exchange, not stored as a blueprint.

| Synthesis | Reading here | In the interface | In the partner | Measure | Development reading |
|---|---|---|---|---|---|
| **First: habit** | Repetition contracted into the living present, which is the spiral's pitch | A's own learning at each traversal; the habit predictors; the circle control | B's own contraction of its repetitions | Revisit drift (the pitch); habit gain; the circle control's loss | Pitch 0.019 a revisit, in 87% of revisits, partner-independent; exact zero at zone 6 |
| **Second: pure past** | The virtual coexists with the present; the actual selects from it | The probability field (virtual) against the sampled zone (actual) | B's own next-zone distribution (virtual) against its realised zone; its entropy is the ceiling | Bits a step each carries about the next response; transduction efficiency | Taught-code pilot: virtual 0.1 to 0.4 bits against actual 2.0 from every start. R2 not yet read |
| **Third: Aion** | The event that severs future from past; what returns is the new | **Entry into the Warp** (the Numogram's own absorbing threshold); an unannounced stance switch in a registered block | B's Warp entry; B's switch | First passage into the Warp by stance and by partner; post-event loss over four steps; detection latency; never recovered | Programmed-source switch: an accumulating predictor reads 10.9 bits a step after it and 51 of 80 never recover; forgetting or an event hazard recover in 2.5 to 3.1 steps. Warp entry by 8 steps from zone 1: 32 of 80 episodes |

Chronos is the step count; the third layer is located in steps but defined by the break. The Warp entry is the one irreversible event the Numogram has by its own rules, and it ends the spiral, so a spiral that never meets it is the exception, not the rule.

## The 45 lemurs as a read-out layer

The full Pandemonium Matrix is now in `experiments/pandemonium/` (45 lemurs, one for each unordered pair of the ten zones, serials 0 to 44 in canonical order; checked complete by `pandemonium.py` and its tests; provenance and the declared omissions in `PROVENANCE.md` and `NAMING_CATALOGUE_SCOPE.md`). Every step of A's and of B's path is read as a lemur (the pair of consecutive zones; a recurrence names none). In the 0.4 Numogram's 29 gates (25 between different zones) 18 of the 45 lemurs have a gate between their two zones (7 both ways, 7 one way, 4 the other) and 27 have none, so a path read step by step can name only 18 of them. The lemur histogram of each path, by stance, is reported as a descriptive layer: which lemur the exchange moves along, as the vocabulary in which an encounter with a possible other would be named. It gates nothing and is never evidence of an entity, as the codebook says of every CCRU name. A 45-way goal (which lemur the partner moves along) is a later rung, not this one.

## The matched linguistic comparison, preserved, and what stands in its way

The relay stage is the pilot's, on 12 new public questions of the same form: for each question and condition, identical wording built only from the reader's choice (no symbol, hash or goal), a precommitted order, at most 24 calls per block, no retries, stop on the first provider error; the explicit choice scored against the revealed stance; all responses and masked pairs saved for independent review of coherence, informativeness and unsupported additions. Added on your word: a language-only arm in which the relay receives the stance decoded directly from the symbols, so that the Numogram's increment over a language-only path is the estimate.

**Two things stand in its way.** (1) The repository's `ANTHROPIC_API_KEY` secret exists but the provider rejected it: in the P3.13 dialogue feasibility run of 27 November (run 45977259793) the request returned HTTP 401 and the run failed at its first provider call. The relay-presence run of 27 November found neither `AMELIA_RELAY_TOKEN` nor `RAILWAY_TOKEN` set. A valid key has to be put in the repository secret by you, under Settings, Secrets, Actions; I never see it, never ask for it and never paste it. (2) You ticked the relay and the blind review without naming a reviewer. I propose a fresh Claude instance given only the masked pairs, with no condition labels and none of my notes, and you if you want to as well. I will not start one without your word.

## Where it runs

Amelia-0.4 on Actions, as you said: a study branch `goal-response-2-20261128` (proposed; **nothing is created or triggered until you approve the branch name**), a workflow `goal-response-2.yml` started by trigger files as in the Orange studies (`pilot.trigger`, `seal.trigger`, `run.trigger`), in the pilot's pinned environment (Python 3.8, torch 1.8.1+cpu). Order: an exploratory block (disclosed in full, entering no result) before the sealed ones; the registration sealed by RFC 3161 before the first sealed block; four sealed blocks of 12 episodes (three of each stance per block), the reader's tables frozen before any test episode, decisions sealed before each reveal; a fifth block of 12 with an unannounced stance switch, reported apart. The Cybergothic engine (`experiments/cybergothic/engine_r7/`, 41 files, verbatim, hashes in `PROVENANCE.md`; standard library only) is not needed by R2 and is there for R3.

## Codes, controls, validity, detectability

- **Source and cap.** Built other. The codebook's cap is I7 with the scrambled-content control and a replication. I propose, as my addition and open to your correction, that this study award no code above I5, with I5 needing U against the content-scrambled partner (B's zones permuted within an episode, same dose and spectrum), and that C against the indifferent, delayed and shuffled partner earn I4. I7 stays reserved.
- **Validity pair, first.** S0 adapted to a two-way stream (my adaptation; say if you want it otherwise): the pairing of cue and response is intact against the same responses shuffled across cues. Z: the mirror must read as us and noise as indifferent, as above. Void if either fails, with the check named.
- **Controls.** Indifferent (monologue), delayed, shuffled and yoked partner; the content-scrambled partner; mirror and noise; the circle control; no-forgetting predictors; the Numogram's own path read through the shared transition read-out (regimes Time-Circuit, Plex, Warp; transition matrix by episode phase; first passage; self-initiated share).
- **Detectability** stated before the run, from the training episodes. **Thresholds:** none set; inherited ones printed first and gating nothing unless you set them. Estimates carry 95% episode-cluster bootstrap intervals; the words are "a difference the study can see" or "no difference the study can see, and it could have seen one of at least [half-width]".

## Charter check and what it does not claim

Nothing here stands in for the Outside. B is a built other and is reported as one. The first pilot's boundary stands: an unknown-source or live-tablet claim needs a separately verified source path and runtime, held-out material, source-independent controls and a separate assessment, and this design does not make it. It does not claim that a lineage's answers are understanding, that a stance is a mind, that a lemur is an entity, or that the three syntheses are tested. It claims what the measures show: how much of a live partner's next response a reader can predict, through which part of the Numogram, and how the exchange behaves when its spiral meets the Warp or the partner's stance breaks.

## Decisions for you (the default is what I will do if you say nothing)

1. **Parameters.** κ_B = 1.0 and κ_A = 0.35, 24 steps, the Warp absorbing as the primary regime and the re-seating rule as a declared secondary arm. *Default: those.*
2. **The branch.** `goal-response-2-20261128` in Amelia-0.4 for the sealed runs. *Default: not created until you say yes.*
3. **The relay.** The key (yours to set), the language-only arm, and who reviews blind. *Default: not run.*
4. **Cap.** No code above I5 for this study. *Default: yes.*
5. **Lemur layer.** Descriptive only, never a gate. *Default: yes.*
6. **Order after R2.** R3 (the population) next, R1 (hidden code) as the bridge only if R2 is void. *Default: that.*

## Development record (unregistered; enters no result)

All in `development/` and `feasibility/`; outputs in the `OUTPUTS*.txt` files beside them. Run with torch 2.15.0 against the pilot's files; the calibration digest matches the pilot's.

- `lineage_pair.py` and `OUTPUTS_lineage.txt`: the live lineage pair, the verification measure, the dose-response, the spiral.
- `stance_reader.py` and `OUTPUTS_stance.txt`: stance reading from the zone path, with and without re-seating.
- `start_zone.py`, `start_zone_predict.py` and `OUTPUTS_start_zone.txt`: the Warp start and the Time-Circuit start.
- `seq_predict.py`, `event_predict.py`, `acquire.py`, `acquire2.py`, `detectability.py` and `OUTPUTS.txt`: the taught-code and hidden-code looks, the switch, the half-widths.
- `feasibility/ecology_probe_look1.py`: the population probe (needs `CYBERGOTHIC_ENGINE`).
