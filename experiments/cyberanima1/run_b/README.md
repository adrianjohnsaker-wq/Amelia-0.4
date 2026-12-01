# CYBERANIMA-1, run 2 (option b): files and order

Specification: `SPEC_RUN_B.md` (committed before any test-seed run; Amendment A1 committed before the control's result was read).

## Order of the run

1. `runb_control.py` → `positive_control_b.json`. The synthetic control of the run-2 predictor. It gates the engine.
2. `runb_engine.py determinism` → `determinism_b.json`. Z: the live run of test replicate 0, repeated; arrays must be identical.
3. `runb_engine.py calibrate` → `calibration_b.json`. Sets the lag L* from calibration seeds (48001 + 2r) only.
4. `runb_engine.py test` → `engine_b_results.json`. Refuses to start unless steps 2 and 3 are on disk and step 2 passed.
5. `runb_analyse.py` → `analysis_b.json`. The decision rules of SPEC section 9 and Amendment A1, computed from the JSON.

Actual order: the determinism check and the calibration ran while the synthetic control was still running (Amendment A2, `SPEC_RUN_B.md`). The test stage still refuses to run without a passing control.

## Files

- `runb_lib.py`: the run-2 predictor (AdaGrad softmax on 4, 8 and 24 windows, prequential gain), the 20 circular-shift surrogates, S0, the time-lag memory, and the exact binomial tail.
- `runb_control.py`: the synthetic control (no engine).
- `runb_engine.py`: the engine dyad (`can2/engine_r7`), per-action recording, the four coupling modes, the mirror and noise validity checks, S0, and the invariants.
- `runb_analyse.py`: the decision.
- `SPEC_RUN_B.md`: the specification and Amendment A1.

## Engine and data

- The engine is read from the local Orange clone (`/home/user/cyberanima1-wt/experiments/cybergothic/can2/engine_r7`), because GitHub has blocked that repository. No Orange code is in this repository. Each result file records the engine's file hashes and the clone's HEAD commit.
- Raw per-action streams (time and zone, every mode, every test replicate) are written to `/home/user/cyberanima1_run_b_data/` (outside the repositories, not pushed). The committed JSON carries SHA-256 hashes of each stream, so a re-run can be checked against them.
- Run-time logs are in `/home/user/cyberanima1_run_b_logs/` (outside the repositories).

## Not in this run

Dose 8 (a descriptive dose-response look), step B (the QUATERMASS-sized run with Amelia), and any claim about the Outside. Every result is labelled as a built-population result.
