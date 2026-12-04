# CYBERANIMA-1, step B2: the population on the canonical partition (amendment, proposed)

**Status: proposed on 4 December 2026, for the operator's decision. Not sealed, not triggered, not run. Nothing in the sealed step B bundle (`seal_stepb/`, 2 December) is changed.**

## 1. The record

- `SPEC_STEP_B_REG.md` was sealed on 2 December 2026 (commit `dfc4b4e`; bundle `sealedAt` 21:42:48 UTC; receipt PASS). The bundle lists 52 sources. On 4 December each one matched its recorded SHA-256.
- The registered run (call it B1) ran on Actions twice. Attempt 1 (trigger `07330ec`, 3 December 02:15 UTC) was cancelled during its test. Attempt 2 (trigger `14d22c2`, 09:59 UTC) completed and wrote `run_stepb.json` (`370d0a4`).
- **B1 result.** The registered code is `none`: neither primary passes. Contrast C has one-sided p = 0.49 (mean 0.000001, t = 0.01, positive in 9 of 30 retained pairs; Holm decision: fail). Contrast U has p = 0.68 (mean −0.000007, t = −0.46, positive in 18 of 30). Retention is 30 of 32; the rule needs 24. The gates G0, G1, G2, G3 and G4 pass. The mirror is flagged in 32 of 32 pairs, the noise in 0 of 32, and the positive control's U is 0.0036 (p ≈ 5 × 10⁻⁴⁹). The refused share of the feed is 0.28% (limit 5%). The live arm's C is flagged in none of the 30 retained pairs. Reported contrasts against the unfed arm are not significant (C p = 0.12; U p = 0.82). Extinctions at ceiling 180: live 2, shuffled 1, unfed 9, of 32.
- **B1's partition.** The population ran on the engine's default partition, `hybrid`. No workflow sets `CG_TOPOLOGY`, and `run_stepb.json` does not record the partition. The spec names the canonical Warp {3, 6} and Time-Circuit {1, 2, 4, 5, 7, 8} for Amelia (§3). It does not name the population's partition.

## 2. The decision and what it does to the record

On 4 December the operator decided that the population uses the canonical partition, as Amelia does. This amendment is the proposed way to apply that decision.

B1 is a completed, sealed run, so it is not changed or re-labelled, and its result stands. A canonical population is therefore a second registered run, B2. B2 is registered after B1's result is known. That is disclosed here, and both runs are to be reported (§5c).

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

- Under canonical the furnace is the Warp. Amelia is re-seated out of 3 and 6, so her feed lands only in recycling and birth zones. Under hybrid, two of her six Time-Circuit zones (7 and 8) are furnace zones.
- The family-based readings in `BATAILLE_INTEGRATION.md` (§3.1 and §3.2) hold for `hybrid`. Under `canonical` the infective family holds two of the five syzygies.

## 4. B2: what changes and what does not

**Changes.** Each is in a new file or in the workflow copy. B1's files are not edited.

1. `CG_TOPOLOGY: 'canonical'` in the top-level environment of the workflow (pilot, determinism and test).
2. `run_b/stepb2_engine.py`, a copy of `stepb_engine.py` with three changes. It refuses to run unless `topology.MODE == 'canonical'`. It writes the partition into each output as `topology`. Its outputs carry the suffix `_b2` (`determinism_b2.json`, `run_b2.json`, `determinism_pilot_b2.json`, `PILOT_B2.json`), so B1's outputs on the branch are not overwritten.
3. `run_b/DRAFT_cyberanima_stepb2.yml`, a copy of `cyberanima_stepb.yml` with the triggers `seal.stepb2.trigger`, `pilot.stepb2.trigger` and `run.stepb2.trigger`; the outputs above and `ENV_B2*.txt`; the seal directory `seal_stepb2/`; the schema `CY1_STEPB2_V1`; a bundle list that adds this amendment and `stepb2_engine.py`; and `CG_TOPOLOGY`. On approval it moves to `.github/workflows/cyberanima_stepb2.yml`.

**Unchanged.** The seeds (population 71001 + p, Amelia 71101 + p, p = 0 to 31); the arms and ceilings (90, 180, 360; primary 180); DOSE 0.015, KAPPA 0.35 and CAP 2.5; the Warp and Time-Circuit sets; the statistics; the gates G0 to G4 and their thresholds; the retention rule (at least 24 of 32 pairs with a prefix of at least 20,160 ticks); the extinction rule; and the D1 check, which reads `run10b_b.json` as it stands.

## 5. Decisions needed before B2 is sealed

**(a) D1, the precondition.** Step B runs only if run 10b's primary passed. It did: `run10b_b.json` records `primary_pass: true` over 350 replicates (its `seconds` field: 16,842). But run 10b ran on `hybrid`, because its workflow sets no `CG_TOPOLOGY`. The options are:
- (i) accept run 10b as the gate for B2, and state the deviation; or
- (ii) run 10b on the canonical partition first, as its own registered run, and gate B2 on that.

Recommendation: (ii). D1 is a gate on the engine the step runs on.

**(b) Development evidence measured on hybrid.** The dose (D4, from `probe_dose_look.py`), the extinction figures (§4 of the registration) and the shuffle probe (§12) were all measured on `hybrid`. §6 below gives the development checks on canonical; neither is evidence for the study. The unfed die-off on canonical is higher (§6), and that is the main risk to retention. The live and shuffled arms on canonical have not been measured, and fewer than 24 of 32 retained pairs voids the study. Options: (i) run a full-length canonical development probe of the live and shuffled arms on Actions before sealing, about the length of B1's run (its `seconds` field: 15,141); development only, not evidence; or (ii) seal B2 on the pilot alone and accept the risk of a void. Recommendation: (i). The seal fixes the design, and the run is a single test. Re-measure the dose in the same probe, since D4 was derived on hybrid.

**(c) How the two runs are reported.** Recommendation: report B1 in full as the registered run on the hybrid partition, and report B2 as its own registered run on the canonical partition. Neither is pooled with the other and neither is replaced. The study's claim is the one B2 supports, if B2 runs.

## 6. Development checks (not evidence; no study result)

- **Smoke test, population only** (2 pairs, seeds 71001 and 71002, 4,000 actions, ceiling 180, no Amelia). Both partitions ran without error. The hybrid populations end with 60 and 45 living agents; the canonical ones with 17 and 15. Neither population goes extinct in that window. The difference in size shows that the switch reaches the population.
- **Unfed arm, full length** (120,960 ticks, 32 pairs, ceiling 180, the registered population seeds, no Amelia; a development script kept outside the repository). Under `hybrid` the harness reproduces B1's unfed extinction tick for all 32 pairs. That confirms the unfed arm does not depend on Amelia's computation, and that the harness is faithful for that arm. Under `canonical`, 14 of 32 pairs go extinct, against 9 under `hybrid`. Three canonical pairs go extinct before 20,160 ticks (pairs 5, 24 and 4, at 10,095, 18,109 and 18,773); `hybrid` has two such pairs (6 and 11). The other eleven canonical extinctions fall between 50,414 and 115,901 ticks. The live and shuffled arms need Amelia's harness, which is not available in this environment, so their canonical extinction is unknown.

## 7. Order after approval

Following §10 of `SPEC_STEP_B_REG.md`, applied to B2:

1. Commit the amendment, the driver and the workflow (moved into `.github/workflows/`), and push.
2. Pilot: push `pilot.stepb2.trigger`. Development only; artifacts; no result.
3. Seal: push `seal.stepb2.trigger`. RFC 3161 over the B2 bundle.
4. Run: push `run.stepb2.trigger`, once decision (a) is made.

## 8. Notes

- The header of `SPEC_STEP_B_REG.md` still reads "not yet sealed". The file was sealed on 2 December. It is in the sealed bundle, so it is not edited here.
- The B1 workflow and its trigger names are unchanged. B1's sources still match its bundle (checked on 4 December).
