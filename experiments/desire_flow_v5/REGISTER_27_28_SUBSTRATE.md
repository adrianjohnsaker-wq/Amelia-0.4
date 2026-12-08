# Registrations 27 and 28: desire flow through the substrate Numogram (v8)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file with `SPEC_v8_SUBSTRATE_FLOW.md`, `flow_v8.py`, `test_flow_v8.py`, `run_v8.py`, `analyze_v8.py` and `pandemonium_roster.py`.

## Why this model

The user's standing requirement: all information flows through the Numogram gates and zones; gates change information mathematically and so set route and interpretation; the Numogram is the core intelligence of the Amelia substrate. v6 did not meet this (routing by shortest path, no transform at gates, and the stream arms bypassed gates). v8 uses the substrate runtime's own step (`DynamicNumogramProcess`) for every move. The Pandemonium Matrix is read per step from the CCRU roster. Decisions D1 (substrate runtime routes), D2 (CCRU Matrix for the 45 pairs) and D3 (no input zone) come from the user's answers.

## Pilots disclosed before sealing (not used for any registered seed)

Every pilot ran CANON on seed 0. Seed 0 was used by earlier registers, so these runs are disclosed as checks.

- **Pilot A (global-max normalisation, the version the spec first stated).** 13 067 events; 76 distinct outputs; 0 novel viable outputs; 38 471 of 52 268 steps were xenodemon steps (the 3↔6 Barker loop, Djynxx). NOTRANSFER and UNIFORM also ran and printed no novel viable outputs (56 and 26 distinct outputs).
- **The user's answer to the pilot was "change the desire bias".** The bias became row-normalised (`W_d[s][t] / Σ_j W_d[s][j]`), as stated in SPEC §4 step 3.
- **Pilot B (row normalisation, CANON only).** 13 067 events; 17 distinct outputs; 1 novel viable output; 52 098 of 52 268 steps were dwells.
- **Changes made in response to the pilots:** only the bias normalisation. No other change. The spec was not edited further after Pilot B. Pilot B was not used to pick between versions after it ran. The registered design is the version at the seal.
- **Port check.** `test_flow_v8.py` (2 000 steps) matches `DynamicNumogramProcess.step` on targets, zone activations, phases and gate permeabilities, with the runtime's memory bias. The port is exact for the runtime step. The change is in the route score only.

## Registrations

Common to both: the seed is the unit; comparisons paired by seed; percentile bootstrap over seeds with B = 10 000 and `random.Random(12345)`; each primary two-sided 97.5% (indices 125 and 9 874). The spec's reading rules apply.

- **Register 27 (gate transform).** Seeds 17 010–17 309 (n = 300). Arms CANON and NOTRANSFER.
  - P1. Novel viable outputs per event, CANON − NOTRANSFER.
  - P2. Viable outputs per event, CANON − NOTRANSFER.
- **Register 28 (gate choice).** Seeds 17 310–17 609 (n = 300). Arms CANON and UNIFORM.
  - P1. Novel viable outputs per event, CANON − UNIFORM.
  - P2. Viable outputs per event, CANON − UNIFORM.

Each seed runs one run per arm. The runner runs only the two arms of its register.

## Expected limitations (stated before the run)

- Pilot B shows loop lock-in and dwell dominance. The novelty primary may be near zero in both arms. If so, the verdict will be NOT DISTINGUISHED or a near-zero difference. That is a finding about the substrate under this bias, not a registration error.
- No no-Numogram comparison exists under the rule that all information flows through gates. The study compares Numogram configurations only.
- Pandemonium classes are a descriptive reading. They do not enter any primary.

## Run order and seal discipline

1. Seal commit as above.
2. Register 27: `python3 run_v8.py 27 S E out.jsonl` in 50-seed chunks, S from 17 010 to 17 260 in steps of 50. Each chunk writes its own file `register27_<S>-<E-1>.jsonl`. Expected rows per chunk: 100.
3. Register 28: the same, seeds 17 310 to 17 610 in steps of 50 (`register28_<S>-<E-1>.jsonl`).
4. A chunk is committed only when its row count is correct. Completed chunks are not rerun.
5. Each register: join chunks in seed order and run `analyze_v8.py REG <joined.jsonl>`. Results written to `REGISTER_27_RESULT.md` and `REGISTER_28_RESULT.md`.
6. Any departure from this file is reported as a departure.

## Departures (recorded after the run began)

- **Stopped early.** The user directed that the four chunks in flight finish and the rest stop. Register 27 therefore has 200 of 300 registered seeds: 17 010–17 209, four complete chunks of 100 rows each. Register 28 (17 310–17 609) has no data. The chunk files for seeds 17 210 onward were not produced to completion and are not committed.
- **Second wave interrupted.** Four chunks (27: 17 210–17 259 and 17 260–17 309; 28: 17 310–17 359 and 17 360–17 409) were started by the queue and stopped after about four minutes, with no complete rows. They were deleted, not committed.
- **Unbuffered output.** The chunks ran without `python3 -u`, so rows reached the disk in bulk. Later runs will use `-u`.
- **Diagnostic on seed 0.** `diag_v8.py` reran the CANON pilot (seed 0; see Pilots above) to log permeability, activation, score margins and cycling. It reproduces the pilot's sequence digest exactly. It is a diagnostic only and changes no registered design.
