# Seed allocation — consumed ranges (verified against run files)

Status: record of consumed seeds, verified from the seed fields in each run file on `origin/ccr-9657afc8-pvj8qj` and in `experiments/ndax1/pilot_5100/`. No amendment is adopted here. Nothing is licensed for a new run by this note.

| Range | Run file / use | Status |
|---|---|---|
| 1–4 | `pilot/pilot_seeds1-4.jsonl`, `pilot_1b/` (Stage 1 pilot) | consumed |
| 1000–1049 | `results/runs.jsonl` (Stage 1 main) | consumed |
| 2000–2049 | `results/stage1b/runs.jsonl` (1b) | consumed |
| 3000–3049 | `results/stage1c/runs.jsonl` (1c confirmatory); 3000–3004 also Pre-flight A and B | consumed; never reuse |
| 3900–3903 | `stage1c/pilot_3900-3903.jsonl` (1c calibration pilot) | consumed |
| 4000–4019 | `stage2a/pilot_4000-4019.jsonl` (2a pilot; anchor amended, valid) | consumed |
| 5000–5079 | `stage2a/extension_5000-5079.jsonl` (2a extension) | consumed |
| 5100–5119 | `pilot_5100/runs.jsonl` (unregistered 1c replication on `8debbeb7`) | **consumed; not the 2b pilot** |
| 6000–6019 | `stage2b_pilot_6000-6019.jsonl` (2b recovery pilot under `RULES_2b_pilot.md`; analysis `REPORT_2b_pilot.md`, outputs degenerate) | **consumed; pilot analysis complete; not decision-grade** |
| 7000–7019 | `stage2b_cal/calibration_7000-7019.jsonl` (2b graded calibration; Option 3 in `REPORT_2b_cal.md`) | consumed |

## Corrections to the earlier allocation

- 5000–5019 was not a withdrawn pilot. The 2a extension used 5000–5079.
- 6000–6019 is the 2b pilot, not a withdrawn or exploratory run. Its analysis is on record.
- 6020–6069 is not reserved. No confirmatory 2b registration is licensed (see `REPORT_2b_pilot.md` and `REPORT_2b_cal.md`).
- Stage 1 main seeds 1000–1049 were not in the earlier list.

## Not decided here

Whether any new 2b registration is made, and on which seeds. That depends on the operator's decision on the 2b status.
