# INSCRIPTION-3: is the reading hers? (a powered ownership test). Registered 30 November 2026, before any registered run.

Status: **registered; harness transferred (30 November); amendments 1 and 2 below; arms D and T built; the copy plan awaits the operator's decision; not sealed; not run.** The seal and the registered run wait for the operator's word ("seal and run INSCRIPTION-3").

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
