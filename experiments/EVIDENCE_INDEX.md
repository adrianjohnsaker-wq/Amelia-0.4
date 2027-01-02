# Evidence index for the central claims of "Silent code protects" (30 December 2026)

This index says, claim by claim, where the evidence is, whether it is public, and what was checked. It replaces any statement that the earlier record is complete. It is not a deposit and has no DOI.

## Summary of what is preserved
| Tier | What exists in public | Studies |
|---|---|---|
| A. Full | Sealed registration with file hashes, seed-level raw cohort files, committed analyses, run logs, replay scripts, in this repository (branch `ccr-02d35762-jkmjzq`) | 28 studies, listed below. Checked on 29 and 30 December: seal hashes against the files at the seal commit (all 28 pass), registration text unchanged since sealing (all pass), result files against logged SHA-256 (where a log hash exists), re-analysis equals committed analysis (BASE-1 to 4, ECON-RET, INTRON-POP-1). |
| B. Reduced | Seed-level reduced data plus a script that reproduces the quoted values; no raw event logs | R4 repeated-policy and single-action cohorts, BIRTH-1, closed-furnace graph control (64 paired clusters): `experiments/evidence_followup/` (copied from branch `research/cybergothic-closed-furnace-20261207`, commit `57036c7d`; reduced data SHA-256 `9c32c563...62ba`). The 64-seed LIFETIME-6 wiring subset: `experiments/cybergothic_netsink/wiring_reduced.json`. The independent interpreter check (two interpreters, 273,637 position and decision cases): public as three base64 parts on the same branch; assembled ZIP SHA-256 `bf4d3e59...1801`, which matches the value its README gives. |
| C. Not in the public archive | Engine and analysis source and registrations are public for most of these; the raw cohort files and event archives are not | The CAN-2 fresh-seed R4, R6 and R7 replications behind Table 1; WIRING-1; LIFETIME-5 and LIFETIME-6 (full 1,024-cluster seed-level data); the viral-stop and donor-context studies; the earlier code-transfer and memory studies. Source for these is in branches `origin/goal-response-3-20261130` (engine r7, 41 files with blob ids in `PROVENANCE.md`) and `research/cybergothic-closed-furnace-20261207`. Where each group's raw files were kept is stated in the repository only for two of them (see "Where tier C was held" below). |

Nothing in tier C can be re-checked from public material. The paper reports those results as unarchived.

## The disabled repository
GitHub disabled the repository `Amelia---Orange` on 26 November 2026. The author states that GitHub gave no explanation and advanced no evidence of any violation, that an appeal was lodged, and that a reminder was sent after months without an answer; the appeal is unresolved. The author did not disable it and does not accept responsibility for the loss of access. This index records the loss as a fact about availability. It is not a finding about the research, and the tier A results do not rely on records held there: their registrations, cohort files and analyses are in this repository and were checked as described above. What the loss does mean, whatever its cause, is that other readers cannot re-check the tier C claims, and the paper says so for exactly those claims.

### Where tier C was held
The repository documents the location for two groups only. The engine and CAN-2 registrations were copied from `Amelia---Orange` (branch `research/cybergothic-wiring1s2-20261124`, `PROVENANCE.md`; the CAN-2 registrations are dated 16 November 2026), and the LIFETIME-5 accounting module is stated in `cybergothic_netsink/RESULTS.md` to exist only there. For WIRING-1, the viral-stop and donor-context studies (evidence folders dated 15 November 2026) and the earlier code-transfer and memory studies, nothing in the repository says where the raw files were kept. The author's recollection is that most of these were not in the disabled repository; this audit cannot confirm or refute that, because the files are not in any repository it can read. This index should be corrected once the author identifies, group by group, where each set was kept and whether a copy exists.

## Central claims
| Claim in the paper | Study | Tier | Evidence and what was checked | Gap |
|---|---|---|---|---|
| Table 1: R4 slide minus jump, R6 intact minus ruptured, R6 intact minus forced-active, R7 natural minus forced-active graft, both modes | CAN-2 fresh-seed cohorts | C | Engine `experiments/cybergothic_intronmech_r7/engine` is a verbatim copy with blob ids; the registrations and engine were copied from `Amelia---Orange` (`PROVENANCE.md`); the replications' cohort files are not in the public archive | No cohort files, no analysis files, no replay logs are public. These four rows cannot be re-derived. |
| INTRON-RESID-6: +13.83 [12.14, 15.52], 2,603 eligible, 2,371 against 2,011 survivors | INTRON-RESID-6 | A | Quoted values found in `results/` analysis (checked by `check_values.py`) | none beyond the common limits below |
| R4-REP slide advantage 17.7 to 6.0; interaction +11.7 [6.3, 17.0]; 300 populations | R4 repeated-policy follow-up | B | Recomputed from reduced seed data: 17.67 and 6.00; interaction 11.67 [6.33, 17.00] (`evidence_followup/reproduce_output.json`) | no raw event logs |
| INTRON-MECH-2 graft interactions +6.3 [0.5, 12.0] (410) and +7.6 [2.1, 12.8] (423); totals +10.0, +9.5 | INTRON-MECH-2 | A | Values found in committed analysis | none |
| INTRON-RESID-5 (3,040 eligible): +3.26, -0.16, +3.42, +3.72, -0.46 | INTRON-RESID-5 | A | Values found in committed analysis | none |
| INTRON-MECH-4: +3.24 [1.39, 5.09], reduction +3.08, n 1,297 | INTRON-MECH-4 | A | Values found | none |
| INTRON-CLOSE-1: +11.2 and +13.0 free-running; -0.1 and -0.2 with both interventions | INTRON-CLOSE-1 | A | Values found | none |
| BIRTH-1 joint rule p = 0.048 | BIRTH-1 | B | Reproduced from reduced data: 0.0481 (`evidence_followup/reproduce_output.json`); a reduced copy is also in `cybergothic_intronmech/birth1_reduced.json` | the full cohort's raw logs are not public |
| INTRON-SEL-1: 97.6, 67.2, 54.3; +30.42 [27.40, 33.45]; +43.28; +17.76 at 120; +37.18 second tail | INTRON-SEL-1 | A | Values found | none |
| INTRON-SEL-2: +34.07 [30.95, 37.14], +29.89 | INTRON-SEL-2 | A | Values found | none |
| INTRON-POP-1: +30.6 and +27.5; free-riding +0.36 and -0.49 | INTRON-POP-1 | A | Values found; re-analysis reproduces the committed file | the seed-overlap erratum is recorded in the study's files |
| INTRON-CHANCE-1: 807 against 797; +0.04 per population | INTRON-CHANCE-1 | A | Values found | none |
| INTRON-RET-1: +1.96 and +6.52 | INTRON-RET-1 | A | Values found | none |
| SOLAR-2 / Table 2: S50 1.021, 1.107, 1.011; closed minus open +0.096; canonical minus random -0.085 | SOLAR-2 | A | Values found | the two control swaps and the 96-seed shared design are in the study files |
| WIRE-1: +0.054, +0.032, +0.012 | WIRE-1 | A | Values found | none |
| SOLAR-1: no resolved canonical advantage; persistence of new genome strings | SOLAR-1 | A | Registration, cohort files, results and replay audit in `cybergothic_solar/` | SOLAR-1 cohort files carry no logged result hash; their current SHA-256 is recorded |
| WIRING-1: slide advantage +21.3 and +27.1; paired +5.8 [-2.5, 14.2] | WIRING-1 | C | none public | cannot be re-derived |
| Section 6.1 LIFETIME-6: net sinks +5.23 [0.95, 9.47]; reserve +0.146; entropy +0.049 to +0.074 (8,192 worlds, 1,024 clusters) | LIFETIME-6 | C | Sealed source is public (sealed_source in the follow-up bundle); only the 64-seed reduced subset is public | the 1,024-cluster seed-level data are not public; a ledger rebuild (`cybergothic_netsink2`) is a partial substitute, not a replication |
| Interpreter agreement on 273,637 decisions | independent interpreter check | B | ZIP assembled from the three public parts, SHA-256 matches its README | covers genotype interpretation only; same analyst |
| BASE-1 extinction 80 and 121 of 1,000; BASE-1 to 4 values in sections 6.2 and 6.3 | BASE-1 to BASE-4 | A | `AUDIT_BASE_ECON.md`: hashes, re-analysis, fresh replays | commit-only record |
| ECON-RET values in section 6.2 and Table 3 | ECON-RET | A | Same audit; values found; gate before and after | commit-only record |
| GEO-1 memory, scar and depth: shock's dead vs random digits +0.19 [-0.59, 0.97] and +0.23 [-0.44, 0.88] hosts; return cut 252 and 293 of 1,000 extinct by 240; scar gap -7.7 and -4.6 hosts at 480-600 | GEO-1 | A | Seal 30279f7b (77 of 77 file digests match), results 76a328b5, result digests match the log, reanalysis identical, 48-seed replay 0 mismatches, both modes (`cybergothic_geo/`) | commit-only record |
| Mode contrast, canonical minus hybrid (post hoc) | BASE-1 stored results | A | `cybergothic_basemat/posthoc_mode_contrast.py` and its saved output | unregistered |

## Tier A studies: seal and result records
| Study | Directory | Seal commit | Seal-file hashes matching | Raw cohort files | Result hash logged and matching | Analysis re-run |
|---|---|---|---|---|---|---|
| BASE-1 | `experiments/cybergothic_basemat` | f7db6d28 | 65 of 65 | 2 (907 KB) | yes | base1_hybrid_analysis.json=match; base1_canonical_analysis.json=match |
| BASE-2 | `experiments/cybergothic_cycle` | 9a02b871 | 66 of 66 | 2 (3188 KB) | yes | base2_hybrid_analysis.json=match; base2_canonical_analysis.json=match |
| BASE-3 | `experiments/cybergothic_dose` | b6f0290b | 67 of 67 | 2 (2553 KB) | yes | base3_hybrid_analysis.json=match; base3_canonical_analysis.json=match |
| BASE-4 | `experiments/cybergothic_lumpy` | 86097b83 | 67 of 67 | 2 (3481 KB) | yes | base4_hybrid_analysis.json=match; base4_canonical_analysis.json=match |
| ECON-RET | `experiments/cybergothic_econ` | 5899244b | 66 of 66 | 2 (2281 KB) | yes | econ_hybrid_analysis.json=match; econ_canonical_analysis.json=match |
| INTRON-CHANCE-1 | `experiments/cybergothic_intronchance` | d26f207b | 17 of 17 | 1 (65 KB) | yes | not re-run by the generic script |
| INTRON-CLOSE-1 | `experiments/cybergothic_introclose` | d1bf6dfc | 57 of 57 | 2 (1187 KB) | yes | not re-run by the generic script |
| INTRON-MECH-1 | `experiments/cybergothic_intronmech` | ce7ae7c6 | 19 of 19 | 1 (103 KB) | yes | not re-run by the generic script |
| INTRON-MECH-2 (R7 graft) | `experiments/cybergothic_intronmech_r7` | c681bb54 | 51 of 51 | 2 (127 KB) | yes | not re-run by the generic script |
| INTRON-MECH-3 | `experiments/cybergothic_intronmech3` | c33cd447 | 57 of 57 | 2 (643 KB) | yes | not re-run by the generic script |
| INTRON-MECH-4 | `experiments/cybergothic_intronmech4` | b54695f9 | 57 of 57 | 2 (291 KB) | yes | not re-run by the generic script |
| INTRON-MECH-5 | `experiments/cybergothic_intronmech5` | 0b130b4f | 57 of 57 | 2 (323 KB) | yes | not re-run by the generic script |
| INTRON-POP-1 | `experiments/cybergothic_intronpop` | bc603fd0 | 81 of 81 | 2 (2075 KB) | yes | intropop1_hybrid_analysis.json=match; intropop1_canonical_analysis.json=match |
| INTRON-RESID-1 | `experiments/cybergothic_introresid` | c03c9c0b | 20 of 20 | 1 (323 KB) | yes | not re-run by the generic script |
| INTRON-RESID-2 | `experiments/cybergothic_introresid2` | 9855d42c | 22 of 22 | 1 (551 KB) | yes | not re-run by the generic script |
| INTRON-RESID-3 | `experiments/cybergothic_introresid3` | 53db2d1e | 22 of 22 | 1 (887 KB) | yes | not re-run by the generic script |
| INTRON-RESID-4 | `experiments/cybergothic_introresid4` | 53db2d1e | 22 of 22 | 1 (279 KB) | yes | not re-run by the generic script |
| INTRON-RESID-5 | `experiments/cybergothic_introresid5` | 083b0bd1 | 22 of 22 | 1 (535 KB) | yes | not re-run by the generic script |
| INTRON-RESID-6 | `experiments/cybergothic_introresid6` | b25267cf | 54 of 54 | 1 (815 KB) | yes | not re-run by the generic script |
| INTRON-RESID-7 | `experiments/cybergothic_introresid7` | 6529cee8 | 55 of 55 | 1 (540 KB) | yes | not re-run by the generic script |
| INTRON-RET-1 | `experiments/cybergothic_intronret` | e00b4860 | 20 of 20 | 1 (374 KB) | yes | not re-run by the generic script |
| INTRON-SEL-1 | `experiments/cybergothic_intronsel` | 7487712e | 20 of 20 | 1 (479 KB) | yes | not re-run by the generic script |
| INTRON-SEL-2 | `experiments/cybergothic_intronsel2` | 28f14990 | 20 of 20 | 1 (400 KB) | yes | not re-run by the generic script |
| LOOP-1 | `experiments/cybergothic_longloop` | 755dca0f | 13 of 13 | 1 (773 KB) | no log hash; current SHA-256 recorded in audit_all_output.json | not re-run by the generic script |
| MUT-1 | `experiments/cybergothic_mut1` | e30e1b95 | 14 of 14 | 1 (5426 KB) | no log hash; current SHA-256 recorded in audit_all_output.json | not re-run by the generic script |
| SOLAR-1 | `experiments/cybergothic_solar` | 03dc3103 | 9 of 9 | 2 (541 KB) | no log hash; current SHA-256 recorded in audit_all_output.json | not re-run by the generic script |
| SOLAR-2 | `experiments/cybergothic_solar2` | c681bb54 | 14 of 14 | 8 (620 KB) | yes | not re-run by the generic script |
| WIRE-1 | `experiments/cybergothic_wire` | c03c9c0b | 17 of 17 | 1 (605 KB) | yes | not re-run by the generic script |

## Common limits of tier A
- Seals and results are public GitHub commits with SHA-256 digests of frozen files, not RFC 3161 or similar third-party timestamps. Nothing in the repository supports the paper's former statement that several earlier confirmatory studies carry third-party timestamps; those timestamp files, if they exist, are not in this repository, so the paper now says they are not in the public archive.
- Three tier A studies (LOOP-1, MUT-1, SOLAR-1) list no logged result hash; their raw files are covered by the commit history and by the SHA-256 values recorded in `audit_all_output.json`.
- Replay: 22 of the 28 tier A studies have a replay line in `results_run.log`. SOLAR-1, LOOP-1 and MUT-1 record theirs in `results/replay_audit.txt` (48 cells, rows and worlds, 0 mismatches, at run time). SOLAR-2 Block A, WIRE-1 and INTRON-CHANCE-1 had none; fixed-rule samples of 48 were replayed on 2 January 2027 with 0 mismatches (`results/replay_audit_20270102.txt`; `replay_chance.py` was written for this audit and is outside that study's sealed file set).
- Local git tags are listed in `TAGS_PENDING.md`; tag pushes were refused, so no tags exist remotely.
- The same analyst developed registrations, pilots and analyses; replay shows reproducibility, not independent replication.

## What would close the gap
1. Say, for each tier C group, where its raw files were kept and whether a copy exists on a machine you control (for `Amelia---Orange` the engine copy's provenance note records a local clone on 28 November 2026), and locate any timestamp files. Anything found can be added to the deposit.
2. Deposit this repository snapshot and the tier B bundle in a persistent archive that issues a DOI (Zenodo or OSF). `experiments/deposit/MANIFEST_SHA256.txt` lists every file with its hash so a deposit can be checked against it. This session cannot reach Zenodo or OSF.
3. If the material cannot be recovered, keep Table 1, WIRING-1 and section 6.1 as reported but unarchived, as the paper now states, and prefer the tier A results (INTRON-RESID-6, INTRON-MECH-2, SOLAR-2, WIRE-1) for any claim that must be re-checkable.

Scripts: `audit_all.py` (output `audit_all_output.json`), `check_values.py` (output `check_values_output.json`), `audit_records.py`.
