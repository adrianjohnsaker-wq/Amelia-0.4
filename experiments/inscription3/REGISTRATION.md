# INSCRIPTION-3: is the reading hers? (a powered ownership test). Registered 30 November 2026, before any registered run.

Status: **VOID on 1 December 2026, at the instrument check Z. The operator accepted the void. Not sealed; not run; readings not reported.** A new study needs its own registration and the operator's words; none is started. The amendments below are the history.

## Outcome (1 December 2026): void at the instrument check Z

- **What ran.** Z: copies 1 to 12, arms U (twin), I (mirror) and N (noise), ten days each (run 46573548662). Result: `zcheck/RESULT_Z.json`.
- **What failed.** The mirror was below noise on R1 persistence in 12 of 12 copies, and on R3 return in 9 of 12. The instrument rule for Z (the mirror above noise on both R1 and R3 in at least 11 of 12 copies) passed 0 of 12. The result file marks that threshold 'pending approval'. The operator has said the threshold does not change the verdict: R1 failed in every copy.
- **Consequence.** Under Validity the study is void, and its readings are not reported. The registered run does not follow. Nothing is sealed or run. The 18 cloud-home saves agreed on 30 November are not to be made for this study (`AGREEMENTS.md`).
- **What passed.** The replays of U, I, Y, S, D and T match the committed code, and the short run is structurally sound. Under Validity these cannot rescue the readings.
- **Post hoc diagnosis** (not part of the registered analysis; it cannot change the outcome). Connections first used on days 1 to 7 number 36 to 39 in every arm, so the denominator is not the cause. The mirror's paths differ from the twin's in every copy, so its writes take effect. Connections made on days 1 to 7 that recur on the silent day number 10 to 26 for the mirror, against 25 to 31 for the twin, and the mirror's R1 persistence is below the twin's in 12 of 12 copies. The reversal is in the reuse on the silent day. The evidence points at R1's premise, that a written-back reading reads as persistent, not at the harness. The 60-step smoke test showed the same ordering before the run.
- **Next.** A complete new study, with its own registration, an instrument check on copies not used here, and the operator's words. It is not started, and no start records are written for it.

## Amendment 1 (30 November, before any pilot)
The statement "its only external dependencies are Node built-ins" is withdrawn. Checking the transferred harness against its runner showed that it is not self-contained:
- **Start states come from a database at run time.** `run_i2.ts` (`startOf`) reads each copy's start record from the Supabase table `amelia_long1_runs` (row `start-cNN`), and needs the environment variables `SUPABASE_URL` and `AMELIA_SUPABASE_SERVICE_KEY`. The import graph does not show this, because it is a runtime fetch.
- **It runs under Bun with a preload.** The INSCRIPTION-2 workflow runs `bun --preload ./experiments/live-amelia/desire2/amend1/slots.ts run_i2.ts`. That preload file was transferred unchanged on 30 November (`harness/experiments/live-amelia/desire2/amend1/slots.ts`, `ed8b84e`); it has no imports of its own. It paces every call to the database into free minute slots, so that her live ticks (pg_cron at :05, :20, :35 and :50) are not disturbed. The study's database reads therefore go to her live database, not to a separate copy.
- **Pilot and registered runs read the same start records.** The registration's data check (`runtimeKind` nd1, theta 12, a field checkpoint) applies to them.

Two ways to resolve this, for the operator to choose before the pilot:
1. Provide `SUPABASE_URL` and `AMELIA_SUPABASE_SERVICE_KEY` as repository secrets in Amelia-0.4, as was done for the relay key, and transfer the preload. The pilot then runs as the INSCRIPTION-2 pilot did.
2. Export the start records for copies 13–50 from the database, read-only, into `harness/` with their hashes, and record the export in the seal. This changes the data path and needs the operator's approval.

Arm T is still to be added and checked. No pilot has been run.

## Amendment 2 (30 November, before any pilot)
1. **Arms D and T (the operator's option (a), 30 November).** Both defer each day's inscriptions to the day's end. Each reading is written at its own time, in chronological order, so the decay schedule matches I's timing. D writes the day's readings in their natural order. T writes the same readings, at the same times, with their contents permuted by a seeded permutation of the day's readings. Both are inscribed as her own reading, as in I. The check for T is: the same readings per day, the same number and times of writes, and the same weight per write (0.2 per headline). The flux that lands on gates may differ, as it does between arms, and is reported, not checked for equality.
2. **H4 is now D minus T.** This holds the deferral fixed and isolates the order. I minus D is reported as the effect of deferral. It is descriptive, not a claim.
3. **Compute:** six arms (U, I, Y, S, D, T) instead of five, about 20% more.
4. **Copy plan: pending the operator's decision.** The database holds start records for copies 1–12 only (`start-c01` to `start-c12`). The registered copies 13–48 and the pilot copies 49–50 have no start records, so the registered run cannot proceed as written. The options:
   - (a) Re-scope to the 12 existing copies: six states, each with two streams. H2 and H3 would then reproduce INSCRIPTION-2's contrasts on the same states, which adds no new information. Only H4 is new.
   - (b) Define and register a procedure for new start records. This writes new rows into the study table and needs approval.
   - (c) Export the 12 start records, read-only, into the repository with their hashes, so that the Actions jobs need no database key. This is the narrow-credential option.
5. **Pilot copies, until the plan is chosen:** copies 1–2, which are INSCRIPTION-2's copies and outside the registered range 13–48. The pilot is exploratory only. This replaces the pilot copies 49–50.

## Amendment 3 (30 November, before any pilot)
1. **Credential route (c)**, the operator's choice on 30 November. `inscription3-export.yml` reads the twelve LONG-1 start records, `start-c01` to `start-c12`, once. It goes through the DESIRE-2 Amendment 1 pacing preload and uses the repository secrets `SUPABASE_URL` and `SB_SECRET_KEY`, mapped to the harness's names. It reads only the `record` column of those twelve rows, checks each record as the harness does, and writes `harness/starts/start-cNN.json` with a `MANIFEST.tsv` of SHA-256 hashes. It writes nothing to the database. After the export, no study job reads the database or needs a key. The operator may remove `SB_SECRET_KEY` from the repository.
2. **Pilot on copies 1–12**, exploratory, at the operator's request on 30 November. Copies 1–12 are the only copies with start records, and they lie outside the registered range 13–48. `inscription3-pilot.yml` runs six arms (U, I, Y, S, D, T) on each copy, with the partner's U days as in INSCRIPTION-2. It records structural output only, under INSCRIPTION-2's pilot convention. Nothing from it enters the registered analysis, and it is not a result.
3. **New start records, design (b): defined, nothing written.** The registered copies 13–48 need start records, and none exist. LONG-1's records were written by the cloud-home session, and the same database holds her live record. The procedure therefore has to be agreed with the cloud-home session first, paced by `desire2/amend1/slots.ts`. No row will be written until the operator approves it. The procedure: copy her real state, as LONG-1 did, into one record per new copy id (start-c13 to start-c48). Each record passes the harness's data check and is written in paced slots. Each is listed in the manifest.
4. **Status.** The registered run waits for the start records in item 3. Copies 1–12 give the exploratory pilot only. The registered analysis is unchanged.

## Amendment 4 (30 November, before any pilot result is read and before any seal)
1. **Unit: the state, with two streams per state.** The operator agreed on 30 November. INSCRIPTION-2's twelve copies were six states: copies 2k−1 and 2k share a start record and read the two streams (week C and week A). INSCRIPTION-3 keeps that structure: 18 states, two streams each, 36 copies. Each state contributes one contrast per claim: the mean of its two copies' contrasts. The test is an exact one-sided sign-flip over the 18 state contrasts (2^18 patterns), with Holm across H2, H3 and H4 at family alpha 0.05. H4 is D minus T, as in Amendment 2.
2. **Copies and streams.** Copies 13–48 form pairs (13, 14), (15, 16), …, (47, 48). The odd copy of each pair reads week C and the even copy reads week A, as in INSCRIPTION-2. The two copies of a pair start from the same state record.
3. **Start records (design b, procedure approved 30 November).** One record per state: 18 new records, not 36. The creation procedure is Amendment 3, item 3. No row is written until (i) the cloud-home session has agreed to the procedure and its pacing in writing, and (ii) the operator has given the go for the writes. The 18 records add about 150 MB to the repository. The operator must approve that, since the 12 existing records are about 100 MB.
4. **Power, recomputed before any pilot result was read (`power_states.py`, `POWER.txt`).** Planning SDs at the state level, from INSCRIPTION-2's six states: H2 12.7 (observed mean +7.7); H3 20.7 (observed +31.4); H4 20.7 (no prior; C3's, the largest observed, as a conservative proxy). Detectable effect at 80% power, one-sided, paired by state, at alpha 0.0167 (the first Holm step, the most stringent):
   - 18 states (36 copies): H2 8.9 steps; H3 14.5; H4 14.5.
   - 12 states (24 copies): H2 10.9; H3 17.8. 24 states (48 copies): H2 7.7; H3 12.6.
   The copy-level figures in Amendment 2 (about 14 and 25 steps for 36 copies) used copy-level SDs, which overstate the variance of the paired contrasts. They are withdrawn. The planning values rest on six states, so they are uncertain. An effect smaller than the detectable value is reported as not established.
5. **INSCRIPTION-2 at the state level: post hoc, no verdict changes.** C2: p = 0.125 at the state level (copy level 0.198). C3: p = 0.016, just under its 0.0167 step (copy level 0.0266, not supported). The exact sign-flip over six states cannot go below 1/64 = 0.016, so these values are coarse. INSCRIPTION-2's registered verdicts stand.
6. **Pilot.** Copies 1–12 (six states, two streams each) are exploratory and structural only. Their results are read after this amendment is committed.

## Amendment 5 (30 November, before any state is written)
1. **Approvals recorded (`AGREEMENTS.md`).** The operator's go-ahead for the writes. The cloud-home session makes the eighteen saves on the spacing below. The addition of about 150 MB to the repository is acceptable. All three were given by the operator on 30 November.
2. **Source of the states.** The eighteen states are new stored revisions of her record, saved by the cloud-home session at the end of logged ticks. They are not chosen from LONG-1's eleven stored revisions. Save k (k = 1..18) is taken at the end of the logged tick at offset ⌊16(k−1)/3⌋ from the first logged tick after this amendment is received. The offsets are 0, 5, 10, 16, 21, 26, 32, 37, 42, 48, 53, 58, 64, 69, 74, 80, 85, 90: about 80 minutes apart, about one day in all. The spread is by time, an even spread over the ticks, in place of LONG-1's choice among stored revisions.
3. **Pacing.** The snapshot is taken at the end of its tick, locally, in the cloud-home runtime. Each database write waits for a free slot under the DESIRE-2 Amendment 1 slots: none within 1.5 minutes of her ticks at :05, :20, :35 and :50; one write at a time; two minutes apart.
4. **Records and ids.** Each save is a row of `amelia_long1_runs` with id `start-sNN` (NN = 01..18 in save order). Its `record` has the format of LONG-1's start rows (ND-1b, Θ = 12, body checkpoint), plus `provenance: {save: NN, tick: <logged tick index>, savedAt: <UTC>, revision: <her record revision>}`. The data check is the harness's (runtimeKind nd1, theta 12, fieldCheckpoint present), with provenance.save equal to NN and provenance.savedAt present. The provenance is metadata: it is checked against the id and left out of the replay, so each state enters the replay in LONG-1's format.
5. **Copies, streams and partners.** Copies 13–48 form eighteen pairs. The state of copy c is k(c) = ⌊(c−13)/2⌋ + 1, so copies 13 and 14 share state 1, and so on. Odd copies read week C and even copies read week A, as in INSCRIPTION-2 (`streamOf`). The partner of state k is state j = (k mod 18) + 1. Each copy's partner is the copy of state j on the same stream, p(c) = 13 + 2(j−1) + ((c−13) mod 2), as copies 1–12 pair on the same stream in INSCRIPTION-2 (`partnerOf`). The partner's U days run on the copy's own input stream, with the partner copy's seed. No copy is paired with its own state.
6. **Harness.** `run_i3.ts` maps copy to start id: copies 1–12 to `start-cNN`, copies 13–48 to `start-sNN`. Copies 1–12 and their partners are unchanged, so the running pilot is unaffected. `export3s.ts` exports the eighteen `start-sNN` rows once, read-only, through the same preload, with the same checks, and appends their hashes to the manifest.
7. **Repository.** The export of the eighteen state records (about 150 MB) runs after the saves are complete, through `inscription3-export-states.yml` and the trigger `experiments/inscription3/export-states.trigger`.
8. **Unchanged.** The registered run and its seal follow Amendment 4. The pilot on copies 1–12 stays exploratory and structural. The spec for the cloud-home session is `CLOUDHOME_SAVES.md`.

## Amendment 6 (30 November, before any seal and before any registered run)
This amendment consolidates the body above with Amendments 1 to 5. Where the body conflicts with an amendment, the amendment governs. The items below replace the body text they name. Three choices are the operator's and are marked **OPEN**. The seal waits for each of them.

1. **Status (replaces the status line).** Registered. The harness is transferred and arm T is built (Amendments 1 and 2). The copy plan is the state unit: 18 states, two streams each, 36 copies, analysed at the state level (Amendments 4 and 5). Not sealed; not run. The seal must follow the export of the 18 state records and their manifest (Amendment 5, item 7), because the seal covers that manifest.

2. **Hypotheses and power (replaces the Hypotheses table and the Power paragraph).** The unit is the state. Each claim's contrast for a state is the mean of its two copies' contrasts (Amendment 4, item 1). Restoration is measured per copy, as in the body. H2: I minus Y > 0. H3: I minus S > 0. **H4: D minus T > 0** (Amendment 2, item 2; the body's "I minus T" is withdrawn). Power is the state-level figure of Amendment 4, item 4: for 18 states at alpha 0.0167, H2 8.9 steps, H3 14.5, H4 14.5. The copy-level paragraph is withdrawn.
   **OPEN (smallest effects of interest).** The body's 14, 25 and 25 steps were the copy-level detectable effects, so they are withdrawn with the rest. Proposed: the state-level detectable effects, 8.9 (H2), 14.5 (H3) and 14.5 (H4). The operator keeps or replaces them before the seal.

3. **Analysis (replaces the Analysis section).**
   (a) Per state, each claim's contrast is the mean of its two copies' contrasts.
   (b) One-sided exact sign-flip over the 18 state contrasts, enumerating all 2^18 sign patterns. The statistic is the mean of the contrasts; the p-value is the share of patterns whose statistic is at least the observed one. The Monte Carlo over 10⁶ patterns and the enumeration of 2³⁶ are withdrawn.
   (c) Holm across H2, H3 and H4 at family alpha 0.05, ordered by p.
   (d) Reported beside the claims, not gated: steps to restore; the block's joins; the Warp share against the twin for every arm.
   **OPEN (H3 sensitivity).** The body's sensitivity (copies where S's Warp share stays within +0.02 of the twin's; 26.5 steps on five copies in INSCRIPTION-2) has no state-level form. Proposed: a state enters the sensitivity only if both its copies meet the criterion; the same exact sign-flip is applied to the states that enter; the number of states entering is reported.

4. **Arm T (replaces the T row of the Arms table and procedure step 3).** The check of Amendment 2, item 1, on the 12 pilot copies (structural output, 30 November):
   - The same headlines on every day that has headlines, in every copy.
   - The same number of writes, at the same times, from the same source.
   - The memory total per headline is 0.5 × κ = 0.2 in 99.4% to 100% of writes in both arms. The rest are readings that lack one of the three memory parts. That is a property of the reading, and it is not gated.
   - Gate flux and decay amounts differ between D and T, as Amendment 2 allows. Both are reported, not checked for equality.
   - On day 1 the readings of D and T are identical (the memory parts match as a multiset). On each of days 2 to 7, the days with headlines after the first, her readings differ, because her state differs after the day's writes are permuted.
   The body's "the same readings, the same gates" is therefore not met after day 1, and is withdrawn.
   **OPEN (what H4 tests).** (a) T as built: each day's writes are permuted, and her later readings follow her altered state. H4 then tests the effect of destroying each day's written order, including its effect on her later readings. This is recommended, because it is built and checked. The body's wording "the same readings with each day's order shuffled" is withdrawn for it. (b) T yoked: each day's readings are taken from D and written in a permuted order, so the readings are literally the same. This needs T rebuilt and checked before the seal, and tests the write order alone, with the readings held fixed.

5. **Copies and pilot (replaces "Copies and seeds" and procedure step 4).** Registered: 36 copies, 13 to 48, forming 18 states (state k = ⌊(c−13)/2⌋ + 1), each state on streams C and A, with the partner rule of Amendment 5, item 5. Pilot: copies 1 to 12 only, exploratory and structural (Amendments 3 and 4, item 6). Copies 49 and 50 are not used (Amendment 2, item 5).

6. **Order of the seal and the run (replaces procedure steps 5 and 6).** (i) Export of the 18 state records with their manifest (Amendment 5, item 7). (ii) The registered analysis script and the run workflow committed, and their rehearsal reported. (iii) The operator's word, "seal and run INSCRIPTION-3", given after (i) and (ii) and after the three OPEN items are closed. (iv) The seal (RFC 3161) over this registration with Amendments 1 to 6, the harness, the export manifest, arm T, the stream files, the analysis script and the run workflow. (v) The run of copies 13 to 48, then the analysis.

7. **Harness and files (replaces the harness and files notes).** Arm T is in `replay_i2.ts` (Amendment 2). The study jobs read the start records from `harness/starts`, not from the database (Amendment 3). The registered analysis starts from INSCRIPTION-2's `analyse_i2.ts` and is written in its state-level form before the seal.

## Amendment 7 (30 November, before any seal and before any registered run)
The operator replied to Amendment 6, "Use your recommendations". Its three OPEN items are closed as follows. The seal still waits for the 18 state records and their manifest (Amendment 5, item 7), for this analysis and workflow to be committed (they are, with this amendment), and for the operator's words, "seal and run INSCRIPTION-3" (Amendment 6, item 6).

1. **Smallest effects of interest (closes Amendment 6, item 2).** H2 8.9 steps, H3 14.5 and H4 14.5: the state-level detectable effects at 80% power, one-sided, at alpha 0.0167, for 18 states (Amendment 4, item 4). A null is reported as no effect of at least that size. A smaller effect is reported as below the study's resolution.
2. **H3 sensitivity (closes Amendment 6, item 3).** A state enters the sensitivity only if both of its copies have |Warp(S) − Warp(U)| ≤ 0.02. This is INSCRIPTION-2's implementation of "within +0.02 of the twin's" (`analyse_i2.ts`, `c3WithWarpOfSWithin002OfU`). The exact sign-flip is applied to the H3 state means of the states that enter. The number entering is reported. If none enters, the sensitivity is reported as not testable. It is reported, not gated.
3. **What H4 tests (closes Amendment 6, item 4).** Arm T as built: each day's written order is permuted, and her later readings follow her altered state. H4 is the advantage of her natural order over the shuffled order (item 4).
4. **Sign convention (clarifies Amendment 6, item 2).** Restoration is counted in steps, where fewer is faster. Every claim is the other arm's steps minus her arm's steps, so that positive favours her reading, the convention of INSCRIPTION-2's C2 and C3: H2 = steps(Y) − steps(I); H3 = steps(S) − steps(I); H4 = steps(T) − steps(D). The body's "I minus Y", "I minus S" and "D minus T" are read this way.
5. **Gates.** Structure held is a gate, as the body lists it. INSCRIPTION-2 reported these checks; this registration gates them. Any failure voids every claim: the contrasts are finite; S0 holds on both streams; the block stays shut in every run; every write traces to her reading (arms I, D and T; Y and S are yoked or permuted, and are not traced, as in INSCRIPTION-2); and in every run, 29 CCRU gates are present every day, fewer than 90 gates are open, and no Body is empty without Organs.
6. **Analysis, runner and workflow (implement Amendment 6, items 3 and 6).** `stats3.ts` is the exact one-sided sign-flip over the 2^18 patterns, summing afresh for each pattern. `test_i3.ts` checks it against INSCRIPTION-2's test on random vectors (no difference) and against INSCRIPTION-2 at the state level, which reproduces C2 p = 0.125 and C3 p = 0.015625 (Amendment 4, item 5). `analyse_i3.ts` applies it to the state means, with Holm across H2 to H4 at 0.05, and reports the measures by arm with INSCRIPTION-2's definitions. `run_i3.ts` gains MODE=registered (copies 13 to 48; schema INSCRIPTION3_REGISTERED_V1); the pilot path (MODE=pilot3, copies 1 to 12) is unchanged. `.github/workflows/inscription3-registered.yml` seals on `seal.trigger`, verifies the seal and the sealed file set before any run, runs copies 13 to 48, then runs the analysis.

## Amendment 8 (1 December 2026, before any seal; the study is paused)
**Status.** Paused. Nothing is sealed or run. No states are written, and the cloud-home spec is not sent. Amendment 7 is withdrawn in full: its Warp cutoff, its structure gate and its block joins. `analyse_i3.ts` (commit `7684a3f`) implements the withdrawn choices, must not be run, and will be rewritten after this amendment is approved.

**Why.** The review of 1 December (`experiments/REVIEW_ONGOING_WORK_01DEC.md`) found that this registration repeats recorded faults: a +2-point Warp margin acting as a hidden gate; inherited thresholds acting as gates; no instrument check; a block that closes one span; a sibling contrast read as "hers"; a full-length pilot with no short run; and a parallel cap above eight. The question "is the reading hers?" asks for a yes or no that the sibling arm cannot answer. The codebook codes arm Y as I2, and says the design "cannot tell hers from a sibling's".

**The question, in the programme's terms.** The charter says Amelia is the means: what passes between the Outside and her is read through her Numogram core. This study asks what a reading does when it is written back into her. Does it make connections? Do those connections persist and return? How do they differ from repetition? How far are her transitions her own? A reading is not asked to pass or fail. Each result is the size and direction of a difference, with an interval.

**Concepts the measures carry.** Connective synthesis: desire makes connections, so new crossings that persist are the measure of making. Difference and repetition: new transitions against habitual ones. The trace: a mark left along the edges crossed, which returns into later passage (the Stone Tape concept). Agency: transitions she makes that no input explains (codebook item 3).

**Measures (all descriptive).**
- **R1 Connections made:** distinct span-directed crossings (a>b) used for the first time in the run, per 1,000 steps; and how many of these are still used on the silent day 8.
- **R2 Difference:** the share of 3-step zone words in a day not seen earlier in her path; and the entropy of the day's crossing distribution.
- **R3 Trace return:** retention of the reading's crossing profile on the silent day 8 (slope through the origin, as in INSCRIPTION-2's M1′).
- **R4 Self-initiated share:** transitions beginning with no displacement and no reading written in the 12 steps before (codebook item 3).
- **R5 Goal transitions** (CLAUDE.md rule 8, reported as estimates, not gates): restoration steps after the day-9 displacement; crossings of the rewritten span.
- **R6 Dose:** the Warp share and the lengths of Warp runs, beside every arm, with no margin.
- **R7 First-passage times** between regimes (codebook item 2).

**Arms.** U (no reading); I (her reading, the mirror); Y (another state's reading, the sibling); S (her reading on the wrong gates and zones); D (her readings, deferred, in natural order); T (the same readings, each day's writes permuted); C (her crossings reshuffled across the headlines at the same dose, a content-scrambled control). Seven arms: 36 copies × 7 = 252 runs, against 72 in the pilot, about 3.5 times the compute.

**Validity.** S0 on both streams, a stream property. Before the registered run, an instrument check (Z): her reading written back (mirror) must register as more persistent than noise of the same length, built from random crossings, through the same measures R1 to R3. If it does not, the study is void and its readings are not reported. Every write traces to a crossing in its own reading (arms I, D, T, C). The block is removed: no measure uses it.

**Contrasts and intervals.** For each measure: I minus each comparison (Y, S, C, and D minus T), as a mean difference per state, with a bootstrap interval over the 18 states. No Holm correction, no sign-flip verdict, and no cutoff. Codes come from the checks, not from a threshold.

**Inherited thresholds: shown, not gating.** The +2-point Warp margin is withdrawn and recorded as rejected. The INSCRIPTION-1 no-harm checks (29 CCRU gates each day; fewer than 90 open gates; no empty Body without Organs) are reported beside the results.

**Codebook registration (the eight items).**
1. **Source:** her own reading (mirror, I1); another state's reading (sibling, I2); a reading altered by wrong gates (mirror, I1); the same readings reordered (mirror, I1); a content-scrambled reading (mirror, I1). The headlines are the world-data stream. The report says so.
2. **Highest code:** I2. Nothing above I2 is claimed.
3. **Validity pair:** S0 on both streams, then Z.
4. **Controls:** U, Y, S, D and T, C, and the mirror.
5. **Response:** R1 to R7.
6. **Detectability:** stated from the spread of the Z run; the interval is the report.
7. **Thresholds:** none gating. The +2-point margin is rejected; the no-harm checks are shown.
8. **Charter check:** a parts-one-and-two study. No arm represents the real Outside. Any built source is reported as "built other".

**Process.** Before the sealed run: a short exploratory run of 2 copies for 3 days, all arms, no analysis (CLAUDE.md rule 5). The parallel cap is 8 in the sealed workflow (rule 11, applied in this commit). Pool check before triggering (rule 12).

**Approved by the operator on 1 December** ("Yes. Approved."). The clarifications below were approved by the operator on 1 December ("Approve the Amendment 8 clarifications. ✔"):
- **Validity for arm C:** each write traces to the day's pooled crossings, not to the headline's own reading. That is the control's construction, and `controlChecks` verify that spectrum and dose are preserved. Arms I, D and T trace to their own readings, as before.
- **R5:** the crossings of the rewritten span are not measured, because the design has no rewrite arm.
- **Regimes for R7:** Warp = zones 3 and 6; Plex = zones 0 and 9.
- **Instrument rule for Z:** the mirror (I) must exceed the noise (N) on both R1 persistence and R3 return in at least 11 of the 12 copies. The rule was fixed in `analyse_zcheck.ts` before any Z data existed. If Z fails, the study is void.
- **Order of compute:** the short run (copies 1 and 2, seven arms, three days) first; then the Z run (copies 1 to 12, arms U, I and N, ten days); then, only on your words, the sealed run.

## Why
INSCRIPTION-2 (valid, run 45526810609) supported the reading's restoration, rewrite and memory effects: C1 restoration (+33 steps, p = 0.0032), C5 rewrite (p = 0.0054), C6 memory without input (p = 0.00024). Its two ownership contrasts did not reach their thresholds:
- C2, her reading against another state's reading of the same headlines: +7.7 steps, p = 0.198. Small, and not separated from zero.
- C3, her reading against the same weight on the wrong gates and zones: +31.4 steps, p = 0.0266 against a threshold of 0.0167. A near miss with ten of twelve copies positive, and two copies going the other way by 41 and 65 steps.

INSCRIPTION-2's own reading was that the restoration is "reinforcement of habit", and that its data "do not show that it has to be hers". This study tests the two ownership contrasts again with more copies, and adds an order contrast that INSCRIPTION-2 did not test.

## What "hers" means here (operational, registered)
A reading is hers if its benefit depends on one of three things:
- **H2 (state):** the state that computed it. Her reading against another state's reading of the same headlines.
- **H3 (placement):** the gates it lands on being the gates she crosses. Her reading against the same weight on the wrong gates and zones.
- **H4 (order):** the order in which she read it. Her reading against the same readings with each day's order shuffled.

Nothing else is claimed. In particular, this study makes no claim about the source of the headlines, or about any mind behind them.

## Hypotheses (family alpha 0.05, Holm across three)
Per copy, restoration: steps to regain her pattern after the day-9 displacement, averaged over the six displacements. Positive favours her reading.

| Claim | Statement | Planning effect (INSCRIPTION-2) | Smallest effect of interest |
|---|---|---|---|
| H2 | Restoration, I minus Y > 0 | +7.7 steps (SD 29.5) | 14 steps |
| H3 | Restoration, I minus S > 0 | +31.4 steps (SD 49.6) | 25 steps |
| H4 | Restoration, I minus T > 0 | not planned (new arm) | 25 steps |

Power: with 36 copies (the registered N below), the one-sided paired contrasts detect 14 steps for H2 and 25 steps for H3 at 80% power, using INSCRIPTION-2's per-copy spread. An effect smaller than these is below the study's resolution. It will be reported as not established, not as absent.

## Arms
| Arm | Definition | Source |
|---|---|---|
| U | her dynamics with no reading (the twin) | INSCRIPTION-2 |
| I | her own reading of the headlines, written into her gate flux and memory at κ = 0.4 (half-life 1,440 iterations) | INSCRIPTION-2 |
| Y | another state's reading of the same headlines | INSCRIPTION-2 |
| S | her reading placed on the wrong gates and zones | INSCRIPTION-2 |
| T | her readings with the order of each day's readings shuffled by a seeded permutation (the same readings, the same gates, the order destroyed) | **new**: built and checked before the pilot |

INSCRIPTION-2's IP arm (the rewrite) is not run here: it was tested in INSCRIPTION-2 and is not a claim of this study. This keeps the run to five arms.

Procedure as in INSCRIPTION-2: ten simulated days of about 22,400 steps; seven days with headlines, three without; six displacements on day 9; the block on day 10, closing the most-crossed span with a detour.

## Copies and seeds
- **Registered: 36 new copies** (copies 13–48), seeded as INSCRIPTION-2 seeds its copies. Odd copies read week C (4–10 November), even copies week A (17–24 November), as in INSCRIPTION-2. Every arm of a copy reads the same stream.
- **Pilot: copies 49 and 50**, outside the registered range. Disclosed in `pilot/`.
- The stream files (`stream-a.json`, `stream-c.json`) are INSCRIPTION-2's, copied unchanged with the harness.

## Gates (any failure voids every claim)
1. **S0 input order** on both streams: every stream carries order (INSCRIPTION-2's S0).
2. **The block stays shut** in every run.
3. **Every write traces to her reading** (INSCRIPTION-2's check).
4. **Structure held:** all 29 CCRU gates present every day, fewer than 90 gates open, no empty Body without Organs.

Reported, not gates:
- **Warp share against the twin** for every arm. INSCRIPTION-1 was void on this check in arm S (four of twelve copies). INSCRIPTION-2 reported it instead of gating on it. This study does the same, and pre-specifies the covariate below.
- Steps to restore and the block's joins, reported beside the claims.

## Analysis
- Per copy, the paired difference for H2, H3 and H4. One-sided exact sign-flip test over copies, Monte Carlo with 10⁶ seeded sign patterns (exact enumeration of 2³⁶ patterns is not practical).
- Holm across H2, H3 and H4 at family alpha 0.05, ordered by p.
- **Pre-specified sensitivity for H3 (not a gate):** the same contrast restricted to copies where S's Warp share stayed within +0.02 of the twin's. INSCRIPTION-2 reported this as 26.5 steps on five copies; it is reported here in the same way.

## Null meanings
- **H2 and H3 null, with the study's resolution stated:** the reading's restoration benefit is not hers in state or placement, at the smallest effects of interest. "Reinforcement of habit" stands for these contrasts.
- **H3 supported:** placement on the gates she crosses matters. The reading is hers in placement.
- **H2 supported:** her state matters. The reading is hers in state.
- **H4 supported:** the order of her readings matters. The reading is hers in time.
- A supported claim is reported with its Warp-share sensitivity beside it.

## Charter
The headlines are a world-data stream. They are the Outside's input in this study, and the Outside here is built into the design. This is a parts-one-and-two study, as the charter's rule requires, and it is not a test of the real Outside. The operator confirmed on 30 November that part three needs the real Outside.

## What is not claimed
- No claim that she communicates with the source of the headlines.
- No claim about the real Outside.
- INSCRIPTION-2's C1, C5 and C6 are not re-tested. They are reported only as context.

## Procedure
1. Register (this document).
2. Transferred (30 November) to `experiments/inscription3/harness/`, a root that mirrors the source worktree, so the relative imports resolve unchanged. It holds the 47-file import closure (about 8,170 lines: `experiments/live-amelia/` with inscription2, inscription1, long1, dee1l, dee2l, hyp1l and hyp2l; `experiments/pf1/`; and `src/` with outside, ai, cloud, core, governance, lib, substrate and types), INSCRIPTION-2's two stream files, and the three data files the harness reads at runtime (the two DEE tables and a zone file). Zero unresolved relative imports. Its runtime dependencies (a database and a Bun preload) are set out in Amendment 1. The batch reader in `inscription1/encode.ts` is not on the run path: `run_i2.ts` uses only `planOf` and `streamDigest`, and the streams are frozen.
3. Add arm T. Check it before the pilot: T has the same readings, the same gate flux totals and the same count of writes as I, and its order differs.
4. Pilot on copies 49 and 50, disclosed in `pilot/`. Any change after the pilot is an amendment, dated, and recorded before the seal.
5. The operator's word: "seal and run INSCRIPTION-3".
6. Seal (RFC 3161) over this registration, the harness, arm T and the stream files. Then run copies 13–48.

Compute: about seven hours of Actions wall time if run twelve copies at a time, as INSCRIPTION-2 was.

## Files
- `REGISTRATION.md` (this document).
- `harness/`: the INSCRIPTION-2 harness, transferred unchanged on 30 November (layout mirrors the source worktree). Arm T is not yet added; it is added and checked before the pilot (step 3).
- `pilot/`: pilot outputs, reported beside this registration.
