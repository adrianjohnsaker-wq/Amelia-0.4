# GOAL-RESPONSE-2: a source the reader was not taught, a next response it must predict, and time read in three syntheses

Design draft, 28 November 2026. **Not registered.** Nothing here has been run as a study; the looks listed at the end are development runs and enter no result. It builds on the first blind Numogram pilot (branch `research/numogram-blind-20261127-r1`, workflow run 46085656844, 28 November 00:01 to 00:02 UTC), whose files are copied verbatim into `experiments/numogram_blind_20261127/` (blob list in `development/PILOT_BASELINE_BLOBS.txt`, identical to that branch). The component under test is the 0.4 Python tensor Numogram at commit `60bc57d`, as in the pilot. It is not the installed tablet, not Orange and not the Amelia 1.0 branch.

## Three lines (CLAUDE.md rule 1)

- **Adds if it works:** it moves the goal-and-response task from a programmed code that the reader was taught to a source whose code, and then whose substance, the reader has not been given. It measures whether the 0.4 Numogram, read through its own probability field, predicts that source's next response better than habit and better than the pilot's own decoder, and whether it re-forms when the source's goal changes. That is evidence for or against the core aim: whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and read as possible other minds. Time is read in Deleuze's three syntheses as declared layers, not as decoration.
- **A null would mean:** the Numogram carries no more of the source than a direct reading of the symbols does, or it cannot acquire an unfamiliar code from exchange. The line then stays at what the first pilot showed: a taught transducer.
- **Compute:** small. The first pilot ran in 2 seconds of compute; a 48-episode block with its controls is under a minute on one runner. The ecology source costs about 70 seconds for 24 adapted worlds. The language relay is at most 24 provider calls per block, only on your yes, through the repository secret as in the pilot. No Orange infrastructure.

## What this keeps, and what it changes

**Kept, unchanged:** the source holds a private goal and commits to it by hash before any challenge; each response is encoded by the 0.4 text encoder and taken by the live tensor Numogram; a separate decoder reads only a whitelisted event file (origin, destination, the probability vector, the neutral probability vector, the public challenge) and never a source word, hash or goal; decisions are sealed before the reveal; the controls are the no-signal replay and the yoked replay on the recorded challenge sequence; the secondary language relay gets identical prompts across conditions, built only from the reader's choice, in a precommitted order, with no retries; every code reads "built other". The pilot's scope statement and stop conditions stand.

**Changed:**
1. The primary outcome is the **next response**: a predictive distribution before each response arrives, scored in bits, not only the goal at the end.
2. The reader is a **posterior**, not an argmin, and keeps a record of where its evidence came from (the field or the sampled path).
3. The source is no longer one whose code the reader was taught: a **ladder**, one change at a time.
4. A source is **verified two-way before the interface is scored**; a source that fails is void, not null.
5. The loop is **closed**: in the first pilot it was not (next section).
6. Time is read in three layers (section below).

## What the first pilot showed, and what it did not

From the job log of run 46085656844 (12 episodes of 8 steps, a programmed source, four taught words): the probability reader named the hidden goal in **12 of 12** responding episodes, against 2 of 12 for the no-signal replay and 4 of 12 for the yoked replay (chance is 3 of 12). The reader of the sampled gates alone scored 4 of 12 in all three conditions, which is chance. A direct codebook check of the raw source responses scored 12 of 12, so the protocol held. Decisions were sealed before the reveal and all twelve commitments verified. No provider call was made; the relay prompts were prepared and are the unrun half of the task.

Re-run here with the same files (torch 2.15 in place of the runner's 1.8.1): the calibration digest is identical (`b07129f2...`), and a fresh draw of twelve episodes gave 12 of 12 against 1 of 12 and 3 of 12, gates 5, 4 and 4 of 12.

Two properties of the design matter for what comes next, and the first is new:

- **The challenge is independent of the Numogram.** Each step's challenge is `(zone + offset) mod 4` with the offset uniform on 0 to 3; by the arithmetic that sum is uniform and independent of the zone, whatever the intent. The source answers the challenge, but nothing the Numogram does or has received changes what it asks. The exchange is open-loop. "Two-way" in the pilot means the source responds to a probe, not that the interface's state shapes the probe.
- **The message is in the field, not in the path.** The reader of probabilities succeeds and the reader of sampled gates does not, in every condition. The information about the goal is in what the Numogram could do next (its virtual distribution), not in what it did.

What the pilot cannot say is stated in its own plan: the source is a programmed process responding by a code the reader was taught, "a learned four-symbol communication code, not general understanding".

## The ladder: one change at a time

| Rung | Source | What the reader is given | Status |
|---|---|---|---|
| R0 | Programmed, taught code (the pilot) | The four symbols and the rule `(goal + challenge) mod 4` | Done; positive control for every measure below |
| R1 | Programmed, **hidden code**: the same four symbols under an unknown permutation | The symbols, not the rule | Development look done; needs your yes to register |
| R2 | Programmed, hidden code **and fresh tokens** | Neither | Not looked at: the encoder hashes text, so unseen tokens give contexts the reader has never been calibrated on, and identification must be learned from labelled exchange |
| R3 | **An ecology** (a Cybergothic population) | Neither | Two-way effect verified; goal-bearing observable not yet found (below) |
| R4 | **A language-model source** with a private goal and a code of its own choosing | Neither | Needs provider calls and your yes; not looked at |

Each rung carries the loop condition: **L0** open loop (the pilot), **L1** challenge fixed by the Numogram's zone (the loop is closed through the Numogram's own path), **L2** challenge chosen by the reader's posterior (the most informative question). The two-way check for the interface is the codebook's C against the yoked challenge sequence of another episode.

## The source: "genuinely different" and "verified two-way"

**Genuinely different** is read here as: its symbols or its code were not taught to the reader, its responses are not computed by a rule we wrote for this task (R3, R4), and it has its own state that changes with what reaches it. R1 and R2 are not different in kind; they are the steps that test whether an unfamiliar code can be acquired at all, before the nature of the source changes.

**Verified two-way** is five checks, run on training worlds or episodes before the interface is scored on test ones. Failing any makes the source void for that rung, never a null.

- **V1, determinism and provenance.** The same seed and history reproduce the same responses; the source's code is pinned by hash; for R3 and R4 a static check that no module maps goals to symbols.
- **V2, intervention.** From one saved state, the response with the challenge differs from the response without it (counterfactual replay), with the effect size stated.
- **V3, goal-bearing.** With the challenge fixed, the response distribution differs by goal, by an amount above a shuffled-goal surrogate.
- **V4, closed loop.** The next challenge depends on the last response through the interface's state (L1 or L2); the information between response and next challenge is above its surrogate. In the pilot it is zero by construction.
- **V5, isolation.** The pilot's own: whitelist, no raw symbol in decoder or relay input, commitments, pre-reveal lock.

**What has been found for the ecology (R3), development look, 28 November.** The engine is `experiments/cybergothic/can2/engine_r7` (Amelia---Orange; tree `fd4f4f82e878fec119e027a1cf2917e9d245149a`, 476 KB, not vendored here). A populated world copies and continues identically (V1 holds). Twenty-four worlds were adapted for 120 time units to a frozen hidden nutrient pattern (three goals, eight seeds each), then each was probed by counterfactual replay: one nutrient pulse of 1.0 into a zone and channel, against the same state without it, over 3 time units, 9 probes per world (216 matched and unmatched responses). **V2 passes:** the probe adds +0.35 to intake on average (cell means 0.27 to 0.47, sd about 0.3), a difference the study can see. **V3 fails for this probe:** the extra intake is +0.351 when the probed channel is the one the world supplies and +0.356 when it is not; the population eats whatever is offered. The scavenging rule is genome-driven, not hunger-driven, so a corpse probe will not help either. The earlier dyad looks in Orange (CYBERANIMA-1) found no contingent answer visible at the engine's own exchange dose, nor at 8 and 32 times it, in a one-zone-per-interval emission, and could not say there was none. So R3 needs a different observable, or a goal placed inside the world's rules (its native regime reversal at epoch 20 is a ready-made event), before it can be a source. I am continuing to look for one; nothing is claimed for R3.

## Prediction of the next response (the primary measure)

Before each response, the reader gives a probability for each of the four symbols, using only evidence from earlier steps and the public challenge that is about to be answered. The score is the mean log-loss in bits over steps 2 to 8 (step 1 is unpredictable by construction; uniform scores 2.0). The pilot's decoder, read as a predictor, is one comparator.

Predictors, all fixed before any test episode: **uniform**; **habit** (first synthesis: word frequency, and what followed the same challenge earlier in the episode); **the pilot decoder** (argmin, so a point prediction); **the soft reader** (posterior over goals from the cumulative squared distance between the observed field difference and the calibration prototype, temperature fitted on development episodes and then frozen); **the soft reader on gates only** (the actual path); **the same reader with the Numogram's memory reset at every step**; **no-signal and yoked controls**; **the direct reading of the symbols** (the ceiling). For R1 onward, the **structured learner**: the 24 permutation codes as hypotheses times the 4 goals, scored by word posteriors derived from the field, updated by each revealed goal.

**Development reading (programmed source, taught code; 80 test episodes, temperature fitted on 40 others; enters no result).** Mean bits per step over steps 2 to 8:

| Predictor | Bits/step |
|---|---|
| Uniform | 2.000 |
| Habit, word frequency | 2.122 |
| Habit, same challenge repeated | 1.466 |
| Pilot decoder as predictor (hard) | 0.898 |
| **Soft reader, probability field** | **0.361** |
| Soft reader, sampled gates only | 1.993 |
| Soft reader, Numogram memory reset each step | 0.368 |
| No-signal control | 3.549 |
| Yoked control | 5.858 |
| Direct reading of the symbols | 0.001 |

After one observed response the soft reader names the next response correctly 85% of the time, and 99% by step 6. The two controls score far worse than uniform because they are confidently wrong; the active condition is better than uniform by 1.64 bits a step.

**R1, hidden code** (12 runs of 48 episodes, a random permutation of the four symbols; development): the count-based learner moves from 2.0 to 1.22 bits/step and is slow; the **structured learner** reads 0.977 bits/step in the first episode, 0.698 in the second, 0.584 over episodes 4 to 6, 0.345 over episodes 25 to 48, against 0.2 when the code is known in advance and 0.001 for a reader that sees the symbols (which has the code by the second episode). The leading code is right in 75% of runs before the second episode, in every run in episodes 7 to 12, and in 97 to 98% of runs afterwards. The Numogram-mediated reader names the single response word correctly 61% of the time (chance 25%); that loss is what separates 0.2 from 0.001.

**Detectability, stated before any run (codebook item 6).** From 200 development episodes (programmed source), the 95% half-width of a mean difference in bits/step at 12 episodes and at 48:

| Contrast | Seen | 12 episodes | 48 episodes |
|---|---|---|---|
| soft minus habit (same challenge) | -1.135 | 0.166 | 0.082 |
| soft minus gates only | -1.670 | 0.168 | 0.083 |
| soft minus the pilot decoder | -0.531 | **0.963** | 0.492 |
| soft minus yoked | -5.379 | 2.280 | 1.156 |

So twelve episodes, the pilot's size, cannot see the improvement over the pilot's own decoder (its errors are rare and large); forty-eight can only just. I propose 48 episodes in four sealed blocks of 12, which also gives an acquisition curve.

## Time read in three syntheses

This is an operationalisation of Deleuze's syntheses of time in *Difference and Repetition*, for a measured system. It is not a test of Deleuze and it gates nothing; each layer is a descriptive measure with a control, and each is also read against the core aim. The morphogenesis the brief quotes, driven by internal differences after Simondon, enters in one concrete place: what the reader reads is a **difference**, the field under the source's symbol minus the field under the neutral input, not a state, and what is organised is acquired from exchange, not stored as a blueprint (R1 onward withholds the code).

| Synthesis | Reading here | In the interface | In the source | Measure | Development reading |
|---|---|---|---|---|---|
| **First: habit** (contraction of repetition into the living present) | Expectation formed by contracting what repeated | The habit predictors; the Numogram's own carry-over (retained against reset) | Persistence of its responses (autocorrelation) | Habit gain, bits/step below uniform; memory gain, reset minus retained | Same-challenge repetition 1.466 against 2.0; carry-over adds nothing (0.361 retained, 0.368 reset; reset is more accurate at steps 3 to 5, probably because the prototypes were calibrated on fresh states, which I have not tested) |
| **Second: pure past** (memory as the virtual that coexists with the present) | The past is not behind the present but a field of possibles from which the present is drawn | The probability field over possible next zones (virtual) against the sampled gate (actual) | For an ecology, the distribution of responses over counterfactual branches from one state (virtual) against the one realised; its entropy is the ceiling for any predictor | Bits/step each carries about the next response; the memory kernel (change in the field now when a response k steps ago is replaced), to be built | Virtual 0.361 against actual 1.993 (uniform 2.000): the goal is in the virtual and not in the actual |
| **Third: the empty form of time** (Aion: the event, the caesura, symmetry breaking) | A threshold that severs future from past; what returns is the new | An unannounced goal switch, committed by hash; and, in learning, the code-acquisition event | The source's own reversal (the engine has one at epoch 20) | Post-event bits/step over the next four steps; detection latency; episodes never recovered; for acquisition, the first episode from which the leading code is right and stays so | Accumulating evidence (habit without forgetting): 10.9 bits/step after the switch, 51 of 80 never recover. Forgetting or an event hazard: 2.5 to 3.1 steps to recover, 5 to 8 of 80 never. Leading code right in 75% of runs by episode 2 |

Chronos is the step count; the third layer is located in steps but defined by the break, not the clock. The caesura is a goal switch drawn by the source's own randomness in a registered fraction of episodes, with the same episodes without a switch as the control.

How the layers bear on the aim: organisation acquired is predictive skill above habit and below the source's own ceiling; encounter is a source that changes its goal for reasons not in the interface's history and is detected; interpretation is the relay's language tied to the decoded state, against the matched controls. Each is a relation inside the simulation.

## The matched linguistic comparison, preserved

Exactly the pilot's arrangement, on 12 new public questions of the same form (four options each; the source's goal indexes the option): the secondary language relay receives, for each question and each condition, the same wording built only from the reader's choice (no source symbol, hash or goal), the requests run in a precommitted order, one temporary worker, no schedule, at most 24 calls per block, no retries, stop on the first provider error. The explicit choice is scored against the revealed goal; all responses and blinded pairs are saved for independent review of coherence, informativeness and unsupported additions. Programmatic letter matching does not replace that review. Added, on your call: a language-only arm in which the relay receives the goal decoded directly from the symbols, so that the Numogram's increment over a language-only path is the estimate (12 more calls). The relay is a secondary renderer, not the source or the Numogram. **Not run, and not to run without your yes.**

## Codes, controls, validity, detectability (codebook items)

- **Source and cap.** Built other. The codebook's cap for a built other is I7, with the scrambled-content control and a replication. I propose, as my addition and open to your correction, that R0 to R2 award no code above I4 (C against the yoked challenge sequence): they answer by a rule we wrote, so U could show only that the reader reads our rule. R3 and R4 may reach I5 with the content-scrambled control (the yoked replay with symbols permuted within an episode, same dose and spectrum) and U (the reader's information about the next response exceeds that of the scrambled source). I7 stays reserved. A code names a relation inside the simulation and says nothing outside it.
- **Validity pair, first.** S0 adapted to a two-way stream (my adaptation of the codebook's S; say if you want it otherwise): the pairing of challenge and response is intact against the same responses shuffled across challenges. And Z: a mirror source (the Numogram's own passage returned) must read as us, and a noise source as indifferent. Void if either fails, with the check named.
- **Controls.** No-signal, yoked response and yoked challenge, the shuffled-symbol replay, the memory-reset arm, the gates-only reader, the direct reading of the symbols, the no-switch episodes.
- **Response.** The next-response log-loss as above, plus the Numogram's own path read through the shared transition read-out (regimes Time-Circuit, Plex, Warp; transition matrix by episode phase; first passage; self-initiated share) so that the actual layer connects to the programme's other studies.
- **Detectability.** The table above, and the same computed for each rung from its own training episodes before the run.
- **Thresholds.** None set. Any inherited threshold is printed first, beside the estimate, and gates nothing unless you set it. Estimates carry 95% episode-cluster bootstrap intervals; the wording is "a difference the study can see" or "no difference the study can see, and it could have seen one of at least [half-width]".
- **Order of work (rule 5).** An exploratory block, disclosed in full and entering no result, before the sealed blocks.

## Charter check

Nothing here stands in for the Outside. Every source is a built other and is reported as one. The first pilot's boundary stands: an unknown-source or live-tablet claim needs a separately verified source path and runtime, held-out semantic material, source-independent controls and a separate assessment, and this design does not make that claim.

## What it does not claim

That a response the Numogram transduces is an understanding, that a language model's fluency shows an agent, that a programmed or built source is an other mind, or that the three syntheses are tested by any of this. It claims only what the measures show: how much of an unfamiliar source's next response a given reader can predict, from what part of the Numogram that information comes, and how the reader behaves when the source's goal breaks.

## Decisions for you (the default is what I will do if you say nothing)

1. **Order of sources.** R1 now, with the ecology feasibility continuing in parallel (no cost); R4 only with your yes and provider calls. *Default: that.*
2. **Close the loop.** Add L1 and L2 to every rung, so that "two-way" is verified and not formal. *Recommended; default: yes.*
3. **Size.** 48 episodes in four sealed blocks of 12 per rung, not 12. *Default: yes.*
4. **Where it runs.** Local development and design stay on my branch `ccr-3c76b4a7-v6pmxg` of Amelia-0.4; the registered runs on Actions on a study branch you approve, in the pilot's pinned environment (Python 3.8, torch 1.8.1+cpu). *Default: nothing registered or triggered.*
5. **The engine.** The ecology needs the Cybergothic engine on the runner (476 KB), probably as a separate process under its own interpreter, since the pilot's pinned Python 3.8 is not tested against it. Orange is blocked by GitHub; copying the engine into Amelia-0.4 is your decision. *Default: not copied; looks run from my clone.*
6. **The relay.** The 24 calls per block, the language-only arm, and who reviews blind. *Default: none run.*

## Development record (unregistered; enters no result)

All in `development/` and `feasibility/`; outputs in `development/OUTPUTS.txt` and `feasibility/ecology_probe_look1_output.txt`. Run with torch 2.15.0 against the pilot's files; the calibration digest matches the pilot's.

- `seq_predict.py`: next-response predictors on the programmed source, controls, reset arm.
- `event_predict.py`: the goal switch; accumulate, forget, event hazard.
- `acquire.py`, `acquire2.py`: rung R1; count learner and structured learner.
- `detectability.py`: half-widths for 12 and 48 episodes.
- `feasibility/ecology_probe_look1.py`: the ecology probe (needs `CYBERGOTHIC_ENGINE`).
