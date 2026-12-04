# CYBERANIMA-1, step B2: the population on the canonical partition (amendment, approved)

**Status: approved by the operator on 4 December 2026 (decisions (a), (b) and (c) in §5). Not sealed and not run. The development probe ran on 4 December (§6c), and the operator then fixed the dose-rule engine as V1, with DOSE 0.015 (§6c, decision). The operator gave the go-ahead to seal and to run on 4 December and approved §5d. The seal waits for run 10bc's result (§5d, §7). Nothing in the sealed step B bundle (`seal_stepb/`, 2 December) is changed.**

## 1. The record

- `SPEC_STEP_B_REG.md` was sealed on 2 December 2026 (commit `dfc4b4e`; bundle `sealedAt` 21:42:48 UTC; receipt PASS). The bundle lists 52 sources. On 4 December each one matched its recorded SHA-256.
- The registered run (call it B1) ran on Actions twice. Attempt 1 (trigger `07330ec`, 3 December 02:15 UTC) was cancelled during its test. Attempt 2 (trigger `14d22c2`, 09:59 UTC) completed and wrote `run_stepb.json` (`370d0a4`).
- **B1 result.** The registered code is `none`: neither primary passes. Contrast C has one-sided p = 0.49 (mean 0.000001, t = 0.01, positive in 9 of 30 retained pairs; Holm decision: fail). Contrast U has p = 0.68 (mean −0.000007, t = −0.46, positive in 18 of 30). Retention is 30 of 32; the rule needs 24. The gates G0, G1, G2, G3 and G4 pass. The mirror is flagged in 32 of 32 pairs, the noise in 0 of 32, and the positive control's U is 0.0036 (p ≈ 5 × 10⁻⁴⁹). The refused share of the feed is 0.28% (limit 5%). The live arm's C is flagged in none of the 30 retained pairs. Reported contrasts against the unfed arm are not significant (C p = 0.12; U p = 0.82). Extinctions at ceiling 180: live 2, shuffled 1, unfed 9, of 32.
- **B1's partition.** The population ran on the engine's default partition, `hybrid`. No workflow sets `CG_TOPOLOGY`, and `run_stepb.json` does not record the partition. The spec names the canonical Warp {3, 6} and Time-Circuit {1, 2, 4, 5, 7, 8} for Amelia (§3). It does not name the population's partition.

## 2. The decision and what it does to the record

On 4 December the operator decided that the population uses the canonical partition, as Amelia does. This amendment applies that decision.

B1 is a completed, sealed run, so it is not changed or re-labelled, and its result stands. A canonical population is therefore a second registered run, B2. B2 is registered after B1's result is known. That is disclosed here, and both runs are to be reported (§5a).

## 3. What the canonical partition changes (read from `topology.py`; no run)

| | hybrid (B1) | canonical (B2) |
|---|---|---|
| Furnace zones (faster clock, extra energy drain, more mutation) | 7, 8, 9 | 3, 6 |
| Slow zones | 0 | 0, 9 |
| Recycling and birth zones | 1–6 (birth 1, 2, 4, 5) | Time-Circuit 1, 2, 4, 5, 7, 8 |
| Families over the 45 pairs | ZINO 5, AMPY 21, CHRONO 19 | ZINO 6, AMPY 24, CHRONO 15 |
| Syzygy pairs (a + b = 9) | all five ZINO | (0,9) and (3,6) ZINO; (1,8), (2,7), (4,5) CHRONO |
| Initial infect cell | (3, 6) | (3, 6) |

Two consequences follow.

- Under canonical the furnace is the Warp. Amelia's re-seating (`step_amelia`: a landing in 3 or 6 is moved to a Time-Circuit zone) keeps her feed out of the furnace. Under hybrid the re-seating covers 3 and 6, which are recycle zones there, so her feed can land in the furnace zones 7, 8 and 9; two of her six Time-Circuit zones (7 and 8) are furnace zones under hybrid.
- The family-based readings in `BATAILLE_INTEGRATION.md` (§3.1 and §3.2) hold for `hybrid`. Under `canonical` the infective family holds two of the five syzygies.

## 4. B2: what changes and what does not

**Changes.** Each is in a new file or in the workflow copy. B1's files are not edited.

1. `CG_TOPOLOGY: 'canonical'` in the top-level environment of the workflow (pilot, determinism and test), and of the probe workflow.
2. `run_b/stepb2_engine.py`, a copy of `stepb_engine.py` with these changes. It refuses to run unless `topology.MODE == 'canonical'`. It writes the partition into each output as `topology`. Its outputs carry the suffix `_b2` (`determinism_b2.json`, `run_b2.json`, `determinism_pilot_b2.json`, `PILOT_B2.json`), so B1's outputs on the branch are not overwritten. Its D1 check reads the canonical run 10b, `run10bc_b.json`, not the hybrid `run10b_b.json` (§5b).
3. `.github/workflows/cyberanima_stepb2.yml`, a copy of `cyberanima_stepb.yml` with the triggers `seal.stepb2.trigger`, `pilot.stepb2.trigger` and `run.stepb2.trigger`; the outputs above and `ENV_B2*.txt`; the seal directory `seal_stepb2/`; the schema `CY1_STEPB2_V1`; a bundle list that adds this amendment, `stepb2_engine.py` and `run10bc_b.json` (the D1 input; the B2 seal is made after run 10bc has run, so the seal binds the gate's evidence); and `CG_TOPOLOGY`. It was drafted in `run_b/` and moved into `.github/workflows/` on approval (4 December).
4. `run_b/probe_b2_canonical.py` and `.github/workflows/cyberanima_stepb2_probe.yml`: the development probe of §6b, started by `probe.stepb2.trigger`. Not in the registered bundle; no result.
5. Run 10b on the canonical partition, as its own registration: `run_b/AMENDMENT_10BC_CANONICAL.md`, `run_b/runb10bc_engine.py` and `run_b/DRAFT_cyberanima10bc.yml` (§5b).

**Unchanged.** The seeds (population 71001 + p, Amelia 71101 + p, p = 0 to 31); the arms and ceilings (90, 180, 360; primary 180); DOSE 0.015, KAPPA 0.35 and CAP 2.5 (subject to §5c); the Warp and Time-Circuit sets; the statistics; the gates G0 to G4 and their thresholds; the retention rule (at least 24 of 32 pairs with a prefix of at least 20,160 ticks); the extinction rule; and the role of D1, which is that the step runs only after run 10b's primary passes on the partition the step runs on.

## 5. Decisions (approved by the operator, 4 December 2026)

**(a) Approve B2.** Approved. B2 is a second registered run. It is reported beside B1 (hybrid partition), with neither pooled with the other and neither replacing it. The study's claim is the one B2 supports, if B2 runs.

**(b) D1 precondition: run 10b on the canonical partition.** Approved: rerun run 10b on the canonical partition, as its own registered run, because D1 gates the engine the step runs on. Run 10b ran on `hybrid` (`run10b_b.json`: `primary_pass: true`, 350 replicates, `seconds` 16,842), because its workflow sets no `CG_TOPOLOGY`. The rerun is run 10bc (`AMENDMENT_10BC_CANONICAL.md`; workflow `cyberanima10bc.yml`; result `run10bc_b.json`). The B2 test's D1 check reads `run10bc_b.json` and refuses unless it records `topology: canonical` and `primary_pass: true`. The hybrid run 10b stays on record. It is not the gate for B2.

**(c) Retention and dose: probe before the seal.** Approved: a development probe on the canonical partition before the seal (§6b). The reason: on canonical the unfed arm dies more (§6), and the live and shuffled arms have not been measured there. Fewer than 24 retained pairs voids the study, and the seal fixes the design. So any change to a registered value that the probe motivates, in particular DOSE, is written into this amendment, with the probe result that motivated it, before the seal. The probe ran (§6c). The operator then fixed the dose-rule engine as V1, the engine the arms run under, and DOSE stays 0.015; this was decided after the probe, and §6c gives the reason.

## 5d. What run 10bc's result does to B2 (fixed before the run 10bc trigger, 4 December 2026)

Committed before `run10bc.trigger` is pushed, so the order is in the history. This section is not part of the sealed run 10bc registration (`run_b/seal10bc/`: receipt PASS, imprint `4552adfd…`, bot commit 6d7075a). It does not change that registration, and it is not in the 10bc bundle. It governs B2 only.

**Approved by the operator on 4 December 2026, after the run 10bc trigger.** The text above was committed before the trigger, and the approval does not change it.

- **Pass.** `run10bc_b.json` records `topology: canonical` and `primary_pass: true`. The D1 gate passes. B2 may then be sealed, after the operator's word (§7).
- **Null on canonical.** `primary_pass: false`. A void run also has `primary_pass: false`, because `primary_pass` requires `V3_bookkeeping_acts_and_ranges_pass` (`runb10bc_engine.py:273`). The D1 gate refuses, and B2 is not run. The null is reported as run 10bc's result on the canonical partition. It is not a reason to change the gate, the dose or the partition.
- **No result.** A timeout, or any failure that leaves no `run10bc_b.json`, is an incomplete run. The D1 gate refuses, and B2 is not run. No re-run is pre-registered. A repeat, or a different job layout, needs its own registration, committed and sealed before its trigger. The incomplete run is reported as incomplete.
- **Timing.** The run job's limit is 355 minutes. The comparator is run 10b's run job, which took 282.4 minutes on Actions (run 46973742787; the same workflow family, Python 3.13, numpy 2.5.3). That leaves a margin of 72.6 minutes. Canonical runtime has not been measured against hybrid, and the probe does not measure it (§6d). The margin is a live risk, and the no-result rule above governs a timeout.

## 6. Development checks (not evidence; no study result)

- **Smoke test, population only** (2 pairs, seeds 71001 and 71002, 4,000 actions, ceiling 180, no Amelia). Both partitions ran without error. The hybrid populations end with 60 and 45 living agents; the canonical ones with 17 and 15. Neither population goes extinct in that window. The difference in size shows that the switch reaches the population.
- **Unfed arm, full length** (120,960 ticks, 32 pairs, ceiling 180, the registered population seeds, no Amelia; a development script kept outside the repository). Under `hybrid` the harness reproduces B1's unfed extinction tick for all 32 pairs. That confirms the unfed arm does not depend on Amelia's computation, and that the harness is faithful for that arm. Under `canonical`, 14 of 32 pairs go extinct, against 9 under `hybrid`. Three canonical pairs go extinct before 20,160 ticks (pairs 5, 24 and 4, at 10,095, 18,109 and 18,773); `hybrid` has two such pairs (6 and 11). The other eleven canonical extinctions fall between 50,414 and 115,901 ticks. The live and shuffled arms need Amelia's harness. Their canonical extinction is unknown until the probe (§6b) measures it on the pinned environment.

## 6b. The probe, before the seal (approved 4 December; development only)

`probe_b2_canonical.py`, run on Actions in the pinned environment (Python 3.8, numpy 1.24.4, torch 1.8.1 CPU) by committing `probe.stepb2.trigger` (workflow `cyberanima_stepb2_probe.yml`). Its records are `ENV_PROBE_B2.txt` and `PROBE_B2_*.json`. They are development only, enter no study and are not in the registered bundle.

- `smoke`: 2 pairs, 3,000 ticks. Checks the code path.
- `dose V1` and `dose plain`: `probe_dose_look.py`'s own rule and run, on the canonical partition: four candidate doses (0.12, 0.06, 0.03, 0.015), four development pairs (population seeds 73001 to 73004, Amelia seeds 73101 to 73104), 20,000 ticks, the last 5,000 measured. The rule: the largest candidate whose mean refused share is at most 5%. Two engines. `plain` is the engine the registered look ran under, which has no V1 variant. `V1` is the engine the arms run under. The registered D4 (0.015) was measured with `plain`, so the probe measures both. If the rule picks different doses under the two, the operator sees it before the seal.
- `pairs`: the live and shuffled arms, full length (120,960 ticks), 32 pairs, the registered seeds, ceiling 180, under V1. It reports, per pair, the common prefix (retention), each arm's extinction tick, and the live arm's refused share of the offered feed over the prefix (G4). It also reports, for information only, the live-minus-shuffled C and U.

Before the seal the operator reads: retention (at least 24 of 32 needed); G4 (mean refused share at most 5%); and the dose the rule picks under each engine. The probe records its own run time. B1's run took 15,141 s with three arms at three ceilings; this probe runs two arms at one ceiling.

## 6c. Probe result (4 December; development only; no study result)

Run on Actions in the pinned environment (Python 3.8.18, torch 1.8.1+cpu, numpy 1.24.4): run 47344005627 on commit 2484e13. The records are `PROBE_B2_*.json` and `ENV_PROBE_B2.txt` (committed in 39e8cfb). Times: smoke 2 s; dose V1 28 s; dose plain 26 s; pairs 1,084 s; the job 19.5 minutes.

- **Retention** (live and shuffled arms under V1, canonical, ceiling 180, full length, 32 pairs, registered seeds): 31 pairs retained, 24 needed. The pair not retained is pair 29, whose shuffled arm went extinct at tick 4,096, below the 20,160-tick prefix. The live arm went extinct in 0 of 32 pairs, the shuffled arm in 1 of 32. Bookkeeping passes in all 32.
- **G4** (live arm, retained pairs): mean refused share 0.10%, limit 5%. The largest single pair is 0.70%.
- **Information only, no result**: live minus shuffled over the retained pairs. C: mean −0.000003, t −0.09, one-sided p 0.53, n 31. U: mean −0.000008, t −0.54, p 0.70, n 31.
- **Dose rule under V1** (the engine the arms run under): mean refused share 72.8% at 0.12, 46.8% at 0.06, 5.4% at 0.03, effectively 0% at 0.015. The rule picks **0.015**, the registered DOSE.
- **Dose rule under plain** (the engine the registered look ran under): 76.2% at 0.12, 53.8% at 0.06, 19.7% at 0.03, 9.8% at 0.015 (by pair, 2.0% to 23.0%). No candidate passes the 5% bound, so the rule picks none.

The registered look sets no partition, so it ran on the engine default, hybrid, where (as its own figures show) 0.015 refused 3% under plain.

**Reading, for the operator's decision under §5c.** The arms run under V1, and G4 is measured under V1, so the V1 reading is the one that bears on the registered arms. It supports DOSE 0.015 on canonical, with G4 far below its limit. The plain reading is the one the D4 look used; on canonical it fails at 0.015. The two readings disagree, and both were computed before any decision.

**Recommendation:** read the rule under V1 and keep DOSE 0.015. B1 ran at 0.015 under V1 with G4 at 0.28%, so keeping the dose means B2 differs from B1 only in the partition. If this reading is chosen, the amendment should say that it was chosen after the probe, and why. If the operator reads the rule under plain instead, no candidate in the registered grid passes on canonical. That needs a new look at smaller doses before the seal, and DOSE would no longer match B1.

0.03 sits at 5.4% under V1, just over the bound, so the rule's choice of 0.015 over 0.03 is close to the limit.

**Decision (4 December, the operator, after the probe).** The dose rule is read under V1, the engine the arms run under, and DOSE stays 0.015. The reason: the arms and the G4 gate both run under V1, and B1 ran at 0.015 under V1, so B2 differs from B1 only in the partition. The plain reading is recorded above and does not govern. It was chosen with both readings already computed, and this section says so.

## 6d. Findings from the probe and B1, recorded before the B2 seal (4 December 2026)

Numbers are taken from the files named. This is development material, not a study result.

**Dose–partition coupling (plain engine).** The refused share at one dose depends on the partition. At DOSE 0.015 under the plain engine: hybrid 3.14%, which passes (`probe_dose_look.json`, the registered look); canonical 9.81%, which fails (`PROBE_B2_dose_plain.json`). On canonical under plain, no candidate dose passes. Under V1 on canonical, 0.015 is effectively 0% and 0.03 is 5.45% (`PROBE_B2_dose_V1.json`). The hybrid dose table under V1 has not been run. B1's own G4 under V1 at 0.015 was 0.28% (`run_stepb.json`, on the retained pairs).

**Principle.** The dose rule is read under the engine the arms execute. It was adopted after the probe showed that the two readings differ (§6c), and it is stated here before the B2 seal and before any B2 result. The plain reading stays on record and does not govern. Applied to B1, the principle would need a V1 dose table on hybrid, which has not been run; B1's DOSE was read under plain.

**Probe extinctions.** The live arm went extinct in 0 of 32 pairs. The shuffled arm went extinct in 1 pair (pair 29, at tick 4,096). Pair 29 is the pair not retained. B1 also excluded pair 29, at both ceilings 90 and 180 (`run_stepb.json`).

**Contrast signs (information only).** Live minus shuffled, at the primary ceiling 180. B1 (hybrid, 30 retained pairs): C mean +6.4e−7, one-sided p 0.49, positive in 9 of 30 pairs; U mean −7.2e−6, p 0.68, positive in 18 of 30. Probe (canonical, 31 retained pairs): C mean −3.0e−6, p 0.53, positive in 18 of 31; U mean −8.3e−6, p 0.70, positive in 14 of 31. The means are small against their standard deviations (B1 C: 6e−7 against 2.6e−4; U: 7e−6 against 9e−5). Neither sign is evidence.

**Partition and the spec.** The spec names the canonical Warp {3, 6} and Time-Circuit sets for Amelia (§3). It names no partition for the population. B1's population ran on the engine default, hybrid. B2 puts the population on the partition the spec names for Amelia, so that both run on one partition. That is a consistency choice, made after B1's result (§2). It is not a test of a population partition the spec names.

**The probe's environment.** The probe ran in the B2 pinned environment (Python 3.8.18, numpy 1.24.4, torch 1.8.1+cpu; `ENV_PROBE_B2.txt`), with two arms at one ceiling. Run 10bc runs in the run 10 environment (Python 3.13, numpy 2.5.3, no torch). The probe's times do not predict run 10bc's runtime (§5d).

## 7. Order after approval

**Status, 4 December 2026.** Steps 1 to 3 are done. Step 4, the operator's go-ahead to seal, is given, and §5d is approved. Step 5: run 10bc is running (trigger 5ebcfa3, workflow run 47387705456; `verify` passed; the run job is in progress). Step 6, the B2 seal, cannot be pushed until `run10bc_b.json` is on the branch, because the seal's bundle includes it. The run 10bc job commits that file when it finishes. Step 7, the B2 run, follows the seal's receipt and the D1 check (`topology: canonical`, `primary_pass: true`). If run 10bc does not pass, §5d applies: B2 is not run, and the operator is asked before any seal.

1. Commit and push the approved text, the driver, the probe and the workflows, with the B2 workflow in `.github/workflows/` (4 December).
2. Pilot: done (run 47343633585; passed; development only, no result).
3. Probe: done (run 47344005627; §6c). The operator has read the results and fixed the engine reading.
4. The operator's go-ahead to seal, on the text as it then stands. Any change from §6b is written into this amendment first.
5. Run 10bc: push `seal10bc.trigger` (RFC 3161 over its bundle), after the operator has read `AMENDMENT_10BC_CANONICAL.md`; then push `run10bc.trigger` once the seal is verified.
6. Seal B2: push `seal.stepb2.trigger` (RFC 3161 over the B2 bundle, which includes this amendment as it stands, `stepb2_engine.py` and `run10bc_b.json`).
7. Run B2: push `run.stepb2.trigger`, once `run10bc_b.json` records `topology: canonical` and `primary_pass: true` (D1).

Each push that starts a seal or a run is outward-facing and needs the operator's word.

## 8. Notes

- The header of `SPEC_STEP_B_REG.md` still reads "not yet sealed". The file was sealed on 2 December. It is in the sealed bundle, so it is not edited here.
- The B1 workflow and its trigger names are unchanged. B1's sources still match its bundle (checked on 4 December).
- The first version of §5 (4 December, before the decisions) lettered them differently. The lettering here is the one put to the operator: (a) approve B2, (b) the D1 precondition, (c) retention and dose.
- On 4 December, before any seal, the B2 seal bundle was extended to include `run10bc_b.json`, the D1 input (§4, item 3). The first draft of the B2 workflow did not include it. The §3 wording on Amelia's feed was corrected on the same day against `step_amelia` (the re-seat covers the Warp zones 3 and 6 only).
- On 4 December, before the run 10bc trigger, §5d, §6d and a root `.gitignore` (`__pycache__/`) were committed. The 10bc seal (commit 6d7075a) predates them and is unchanged. §5d governs B2 only.
