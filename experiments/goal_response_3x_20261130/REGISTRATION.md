# GOAL-RESPONSE-3X: registration of an extension of GOAL-RESPONSE-3 by 96 episodes (30 November 2026)

Registered before any extension block is run. It is sealed (RFC 3161) with the files it uses; after sealing, a change is a new study. **The design, the code, the fitted tables, the engine and the 0.4 source are those of GOAL-RESPONSE-3, unchanged and verified by hash**: `../goal_response3_20261130/REGISTRATION.md` and `DESIGN.md` are the design, by reference. This document fixes only what an extension adds: the seeds, the number of blocks, what is read, and what the extension can say.

**The operator's word.** GOAL-RESPONSE-3 read I4: the live population's two-way gain exceeded the delayed, shuffled and uncued partner, and did not clearly exceed the content-scrambled one (+0.061 bits a step [-0.015, +0.138]; it could have seen a difference of at least 0.076). Its results note (`../goal_response3_20261130/RESULTS.md`) offered "an extension of this study (new seeds, more blocks, a new registered study): about 96 more episodes would put the content-scrambled contrast's half-width near 0.054 and probably decide I4 or I5". On 30 November the operator replied: "Extend GOAL-RESPONSE-3 with about 96 more episodes as a new registered study✔". The eight blocks follow that offer. The study lives on the study branch of GOAL-RESPONSE-3 (`goal-response-3-20261130`), in its own directory, workflow (`goal-response-3x.yml`) and trigger files, so as not to touch that study's sealed files.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the difference GOAL-RESPONSE-3 saw only as a point estimate, between the live population and the same answers permuted within windows of six steps, is real and of the order of +0.06 bits a step. That is whether the interface's reading of the population's policy uses the *timing* of the answers (their order, when they follow the cue) and not only their distribution. It bears on the core aim (whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and read as possible other minds) at the point where the previous study stopped: I4 (the live partner differs from the delayed, shuffled and uncued) or I5 (also from the content-scrambled).
- **A null would mean:** the extension reads I4: no difference the study can see between the live and the content-scrambled partner, with the size it could have seen stated (about 0.054 bits on the 96 new episodes); the interface's reading of the population would then rest on the distribution of the answers more than on their timing.
- **Compute:** about 20 minutes on one runner (seventeen blocks of about 30 seconds and three analyses); no provider call, no database, no secret.

## 2. Design (frozen; unchanged from GOAL-RESPONSE-3)

The interface (a 0.4 tensor Numogram), the partner (a Cybergothic population, engine r7, in a separate process, its private cue policy drawn and committed by hash: *attend*, *complement*, *avoid*, *indifferent*), the loop, κ_A = 0.35, 24 steps, the Warp absorbing as primary and re-seating as the secondary arm, the eight arms and the mirror and noise episodes, the learned readers at 0, 10, 25, 50, 100 and 200 labelled episodes per policy (headline 200) from the sealed tables `TRAINING_MODEL.json` and `TRAINING_MODEL_RESEAT.json` (not refitted), the policy-blind reader, the hazard of 0.08 for the switch block, the isolation protocol, the statistics (95% episode-cluster bootstrap, 20,000 resamples, seed 20261128), S0 in the form of GOAL-RESPONSE-3 (the symbols reader), Z, and the codes (cap I5, "built other"): all as `../goal_response3_20261130/REGISTRATION.md` sections 2 to 4, by reference. The files are the `*.py`, the tables and `bank.json` of that directory and the sealed GOAL-RESPONSE-2 helpers it imports, which this study's seal lists with their hashes; its verify job also checks that every file in GOAL-RESPONSE-3's own sealed bundle (137 files) still has its sealed hash.

**New: the blocks.** Primary: blocks 40 to 47, twelve cases each, three of each policy (96 episodes). Secondary arm: the same eight blocks, the same seeds, with the re-seating rule and its table. Switch block, reported apart: block 48. Seeds: interface `62,000,000 + 10,000·block + 100·i` (mirror +50, noise +70), population seed = interface + 1, as in GOAL-RESPONSE-3; these blocks lie outside its blocks 0 to 5, its rehearsals (8 to 11, 13, 20 to 35) and its training seeds (from 92,000,000). Environment: Actions on the pinned one (Python 3.8, torch 1.8.1+cpu, numpy 1.24.4).

**The registered reading.** The code is read by the sealed rule on the **96 new episodes** alone. The quantity the extension exists for is the live minus content-scrambled two-way contrast and its interval; it is reported first. The extension was chosen because that contrast was borderline in the previous study, so the **pooled description** (GOAL-RESPONSE-3's registered blocks 1 to 4, its committed result files hash-listed in this study's bundle, together with the 96 new episodes: 144) is the best estimate of the size, and it is descriptive: its interval is not a clean test, because the first forty-eight episodes motivated the extension. Its code is printed and is not this study's code.

## 3. What is measured

As `../goal_response3_20261130/REGISTRATION.md` section 3: the learning curve at six volumes, the next-response loss of each reader and of the field reader on every control arm, the policy accuracy, the two-way gain on each arm's own stream and its contrasts (live minus delayed, shuffled, uncued, yoked, content-scrambled, no signal; the same over the policy-blind reader, descriptively), the information measure, S0 and Z, the spiral, the Warp, the population's answers, the lemur layer, the switch block, the secondary arm. No threshold is set by the operator; every estimate carries its interval; the words are "a difference the study can see" or "no difference the study can see, and it could have seen one of at least [half-width]". **Codes:** void (V) if S0 or Z fails on the primary arm; I4 if the live two-way gain of the field reader exceeds the delayed, shuffled and uncued partner with the interval's lower end above zero in all three; I5 if it also exceeds the content-scrambled partner on the same terms; I0 otherwise.

## 4. Validity (void, not null)

As GOAL-RESPONSE-3: void if the self-test fails, a block's commitments or lock fail, a source blob or a sealed file differs, or S0 or Z fails on the primary arm. A failed gate on the secondary arm or the switch block voids that reading only. A block that fails is reported as void and not replaced; nothing is re-run to get a different result.

## 5. Detectability, stated before the run

GOAL-RESPONSE-3's registered contrasts (48 episodes): live minus delayed +0.421 [+0.260, +0.591], shuffled +0.201 [+0.094, +0.320], uncued +0.755 [+0.482, +1.052], content-scrambled +0.061 [-0.015, +0.138]. The seven rehearsal readings of forty-eight episodes put the content-scrambled contrast at +0.03 to +0.10 (lower ends -0.032 to +0.024). With ninety-six new episodes its half-width should be about 0.054 (the registered 0.076 scaled by the square root of 48/96), and about 0.044 for the pooled 144. For that contrast, with a half-width of 0.054, the chance that the interval's lower end is above zero is about 0.11 if the true contrast is +0.02, 0.19 at +0.03, 0.31 at +0.04, 0.44 at +0.05, 0.66 at +0.065, 0.83 at +0.08 and 0.95 at +0.10 (a normal approximation). The other three contrasts the code needs are far from zero (the shuffled partner's lower end was +0.094 here and +0.06 to +0.17 in the rehearsals), so I4 is near certain and **the whole question is whether I5 is reached: a coin flip if the true size is +0.05, likely at +0.08, unlikely below +0.03; and a reading of I4 would mean the study could not see a difference of about 0.05 bits per step between the live and the content-scrambled partner, not that none exists.**

## 6. Inherited thresholds

None. GOAL-RESPONSE-3's reading (I4) is not a threshold for this study.

## 7. What has been seen, in full (CLAUDE.md rule 5)

Nothing from blocks 40 to 48. Everything in GOAL-RESPONSE-3 (`../goal_response3_20261130/RESULTS.md` and its sealed files): its pilot, its registered run (blocks 1 to 4, the secondary arm, the switch block 5), its seven local rehearsal readings (blocks 8 to 11 and 20 to 35), its development looks and the unsupervised look. The GOAL-RESPONSE-2 replication (`../goal_response_2r_20261130/`) read I5 on a different partner and has no bearing on this design. The relay stage of GOAL-RESPONSE-3 stopped at its first call on 30 November with HTTP 401 (the provider rejected the key) and is not part of this study.

## 8. Limits

As GOAL-RESPONSE-3's: the policy is ours; the acquisition is supervised (the tables are fitted on labelled episodes); the interface knows what it sent; the structure-only baseline is worse than uniform on a population that answers the cue, so the size of the two-way gain is large and the code is sensitive to the baseline (against the policy-blind reader the contrasts that are seen differ, and the registered rule is the sealed one); the circle control changes the cue distribution. In addition: the extension was motivated by a borderline contrast, so the pooled description is not a clean test; and ninety-six episodes can still miss a contrast of 0.03.

## 9. Not claimed

That a population's answers are understanding, that a policy is a mind, that a lemur is an entity, that the spiral or the three syntheses are tested rather than measured, or anything about the Outside. Every code reads "built other".

## 10. Amendments

None. After the sealed result, an extension would be a new registered study, run only on the operator's word.
