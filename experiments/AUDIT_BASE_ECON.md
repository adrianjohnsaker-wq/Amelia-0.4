# Audit of the BASE-1 to BASE-4 and ECON-RET records (29 December 2026)

Script: `experiments/audit_records.py` (run from `experiments/`; reads the public git history). Replay: each study's own `replay_*.py` on its stored results, run fresh on 29 December.

| Study | Seal commit | Results commit | Seal-file hashes match files at seal | Registration text unchanged | Result files match logged SHA-256 | Re-analysis equals committed analysis | Fresh 48-seed replay |
|---|---|---|---|---|---|---|---|
| BASE-1 | f7db6d28f9fda2860c492fff14c137a40bc43c78 | 8335bed074ab0a294d1e035d49e27d5bfde396bb | 65 of 65 | yes | 2 of 2 | both modes, exact | 0 mismatches, both modes |
| BASE-2 | 9a02b87132dea722588d4eb6edc91a469a0b17f7 | 13133c0ec24283f1f20931f9711425f13f8f8f02 | 66 of 66 | yes | 2 of 2 | both modes, exact | 0 mismatches, both modes |
| BASE-3 | b6f0290b5cf422d1270e15a79536ccb1332ba045 | df1b4d4e3d697be2f308d606683773781ab3565a | 67 of 67 | yes | 2 of 2 | both modes, exact | 0 mismatches, both modes |
| BASE-4 | 86097b83b4d24b7db736a0d7f2f5f05e52369302 | 44bf50caa1a3f49953872ee3d2ccef80337855cc | 67 of 67 | yes | 2 of 2 | both modes, exact | (logged at run time: 0 mismatches) |
| ECON-RET | 5899244b99a4c9bc5127a7616f95abcc874724f0 | 50b87955fa5c07808432341925f9894c790166d3 | 66 of 66 | yes | 2 of 2 | both modes, exact | (logged at run time: 0 mismatches) |

Every study's run log shows its gate passing before and after the cohort.

## Paper values compared with the committed analyses
Matched: BASE-1 extinction (80 and 121 of 1,000; intervals [6.4, 9.7] and [10.1, 14.1]), entropy, abundance and lineage contrasts; the equivalence of inert and mutated return; BASE-3 Table 4 doses and the vault; half-share against vault; abundance, meltdown and living-host means; same-lineage entropy.

Corrected in the condensed paper (all in section 6.2):
1. The full-share placement contrast was written "one random host minus all living hosts" with values that the analysis file defines as all living hosts minus one random host (−2.1 [−5.2, +1.1], −0.5 [−3.2, +2.2]); the label was reversed and is corrected.
2. "Zone-mate allocation gave differences of +3.2 and +1.2" lacked a direction and intervals; it is all living hosts minus zone-mate, +3.2 [+0.1, +6.4] hybrid (unadjusted interval excludes zero; not supported after Holm) and +1.2 [−1.5, +3.8] canonical.
3. The same-lineage return dose was given as "about 160 against 430"; the saved means are 155 and 123 corpses per world against 428 and 424 (hybrid, canonical).
4. The post hoc mode-contrast extinction upper bound was 6.6; the committed script gives 6.7. That contrast (`cybergothic_basemat/posthoc_mode_contrast.py`, `results/base1_posthoc_mode_contrast.json`) had not been saved before and is now.

## What the audit does not show
The records are public GitHub commits, not RFC 3161 timestamps; commit dates are the committer's. The audit confirms internal consistency (sealed files, stored results, analyses) and reproducibility of the stored records, not that the registration predates the data in a third-party sense, and not an independent reimplementation.
