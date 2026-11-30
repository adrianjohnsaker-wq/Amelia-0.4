# GOAL-RESPONSE-2R: registration of a replication of GOAL-RESPONSE-2 (30 November 2026)

Registered before any replication block is run. It is sealed (RFC 3161) with the files it uses; after sealing, a change is a new study. **The design, the code, the constants and the 0.4 source are those of GOAL-RESPONSE-2, unchanged and verified by hash**: `../goal_response_20261128/REGISTRATION.md` and `DESIGN.md` are the design, by reference. This document fixes only what a replication adds: the seeds, the number of blocks, what is read, and what a replication can say.

**The operator's word.** GOAL-RESPONSE-2 read I5 on forty-eight episodes with a thin margin (the lower ends of its C intervals 0.013 to 0.019 bits a step), and a local rehearsal of the same design on other seeds read I0. Its results note (`../goal_response_20261128/RESULTS.md`) offered "a replication: the same registered design on new seeds (blocks 6 and 7, say, and four more), a new registered study". On 30 November, asked whether to run it, the operator replied "GR2 replication✔" (in the same reply as "Seal and run GOAL-RESPONSE-3✔"). The six blocks follow that offer. The study lives on the study branch of GOAL-RESPONSE-3 (`goal-response-3-20261130`), in its own directory, workflow (`goal-response-2r.yml`) and trigger files, so as not to touch that study's sealed files; no new branch was created.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the code GOAL-RESPONSE-2 read holds on seventy-two new episodes: I5, that is, a live lineage's two-way gain (what reading its stance adds to the interface's own structure) exceeds that of the delayed, shuffled, uncued and content-scrambled partner. That is a thin reading of the core aim (whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and read as possible other minds, here with a built other of the interface's own kind); a replication says whether it was a fluke.
- **A null would mean:** the replication reads I0 or I4: the registered I5 was not replicated, and the rehearsal's I0 would be the better guide to the size of the effect, with the size the study could have seen stated.
- **Compute:** a few minutes on one runner (the registered run of GOAL-RESPONSE-2 took two minutes for forty-eight episodes); no provider call, no database, no secret.

## 2. Design (frozen; unchanged from GOAL-RESPONSE-2)

The interface (a 0.4 tensor Numogram), the partner (a second Numogram, the live lineage, in a separate process, its stance drawn and committed by hash), the loop, κ_B = 1.0 and κ_A = 0.35, 24 steps, the Warp absorbing as primary and re-seating as the secondary arm, the eight arms (live, circle, uncued, yoked, delayed, shuffled, content-scrambled, no signal) with the mirror and noise episodes, the readers (field, path, structure-only, symbols, habit, uniform, the partner's own virtual), the floor δ = 0.02 for both arms, the hazard of 0.08 for the switch block, the isolation protocol, the statistics (95% episode-cluster bootstrap, 20,000 resamples, seed 20261128) and the codes (cap I5, "built other"): all as `../goal_response_20261128/REGISTRATION.md` sections 2 to 4, by reference. The files are `run_gr2.py`, `analyse_gr2.py`, `grlib.py`, `decoder.py`, `reference_reader.py`, `source_lineage.py`, `bank.json`, `CONSTANTS_FITTED.json` of that directory, which the seal of this study lists with their hashes; its verify job also checks that every file in GOAL-RESPONSE-2's own sealed bundle still has its sealed hash.

**New: the blocks.** Primary: blocks 6, 7, 12, 13, 14 and 15, twelve cases each, three of each stance (72 episodes). Secondary arm: the same six blocks, the same seeds, with the re-seating rule. Switch block, reported apart: block 16. Seeds: interface `61,000,000 + 10,000·block + 100·i` (mirror +50, noise +70), partner = interface + 1, as in GOAL-RESPONSE-2; these are block numbers it declared unused, and none overlaps its blocks 0 to 5, its rehearsal (8 to 11) or its training seeds (from 91,000,000). Environment: Actions on the pilot's pinned one (Python 3.8, torch 1.8.1+cpu, numpy 1.24.4).

**New: the pooled description.** Beside the replication's own reading, the same analysis code is run on GOAL-RESPONSE-2's registered blocks 1 to 4 (its committed result files, hash-listed in this study's bundle) together with the six replication blocks: 120 episodes. It is descriptive, labelled "pooled", and its code is not the replication's code.

## 3. What is measured

As `../goal_response_20261128/REGISTRATION.md` section 3: the next-response loss of each reader and the field reader on every control arm; the stance accuracy; the two-way gain on each arm's own stream and its contrasts (live minus delayed, shuffled, uncued, yoked, content-scrambled, no signal); the information measure; S0 and Z; the spiral, the Warp, the lemur layer; the switch block. No threshold is set by the operator, every estimate carries its interval and the words are "a difference the study can see" or "no difference the study can see, and it could have seen one of at least [half-width]". **The replication's code** is read by the sealed rule (`analyse_gr2.codes`) on the six primary blocks: void (V) if S0 or Z fails; I4 if the live two-way gain of the field reader exceeds the delayed, shuffled and uncued partner with the interval's lower end above zero in all three; I5 if it also exceeds the content-scrambled partner on the same terms; I0 otherwise. I5 replicates the registered reading, I4 replicates it in part, I0 does not.

## 4. Validity (void, not null)

As GOAL-RESPONSE-2: void if the self-test fails, a block's commitments or lock fail, a source blob or a sealed file differs, or S0 or Z fails on the primary arm. A failed gate on the secondary arm or the switch block voids that reading only. A block that fails is reported as void and not replaced; nothing is re-run to get a different result.

## 5. Detectability, stated before the run

GOAL-RESPONSE-2's registered contrasts (48 episodes): live minus delayed +0.030 [+0.013, +0.047], shuffled +0.034 [+0.017, +0.053], uncued +0.031 [+0.016, +0.048], yoked +0.037 [+0.019, +0.055], content-scrambled +0.030 [+0.013, +0.049], no signal +0.055 [+0.034, +0.076] (half-widths 0.016 to 0.021). Its local rehearsal on other seeds (48 episodes): +0.015 (delayed, shuffled, content-scrambled), +0.023 (uncued), +0.019 (yoked), the intervals against the delayed, shuffled and content-scrambled partner crossing zero. With seventy-two episodes the half-widths should be about 0.013 to 0.017 (smaller by the square root of 48/72), and about 0.010 to 0.013 for the pooled 120. For one contrast, with a half-width of 0.015, the chance that the interval's lower end is above zero is about 0.98 if the true contrast is +0.03, 0.74 at +0.02, 0.50 at +0.015, 0.26 at +0.01 and 0.03 at zero (a normal approximation; the four contrasts the code needs are positively correlated, so the chance that all four are above zero is lower than the single ones). **So if GOAL-RESPONSE-2's registered contrasts are right, I5 is the likely reading; if the rehearsal's are, I0 or I4 is as likely as not; and a reading of I0 or I4 would mean the study could not see a contrast of about 0.02 bits per step, not that none exists.**

## 6. Inherited thresholds

None. The code GOAL-RESPONSE-2 read is not a threshold for this study.

## 7. What has been seen, in full (CLAUDE.md rule 5)

Nothing from blocks 6, 7 and 12 to 16. Everything in GOAL-RESPONSE-2 (`../goal_response_20261128/RESULTS.md` and its sealed files): its pilot (block 0), its registered run (blocks 1 to 4, secondary arm, switch block 5), its local rehearsal (blocks 8 to 11) and its development looks. GOAL-RESPONSE-3, an unrelated design, was sealed on this branch at 09:32 UTC and run from 09:33 while this registration was written; its result has no bearing on this study.

## 8. Limits

- The partner is a Numogram of the interface's own kind and its stance is a policy over a cue we wrote; 95% of the interface's skill at predicting it was its own structure, and what reading the stance adds is small (about 0.03 bits a step). A replication says whether that small increment holds across seeds, not whether the design measures what it is meant to.
- The interface perceives its partner along its own gates only (47% of steps in GOAL-RESPONSE-2); the re-seating arm shows how much of that is the absorbing rule.
- Seventy-two episodes can still miss a contrast of 0.015 (section 5). The pooled description includes data already seen and is not a replication.
- The relay stage is not part of this study and is not run.

## 9. Not claimed

That a lineage's answers are understanding, that a stance is a mind, that a lemur is an entity, that the spiral or the three syntheses are tested rather than measured, or anything about the Outside. Every code reads "built other".

## 10. Amendments

None. After the sealed result, an extension would be a new registered study, run only on the operator's word.
