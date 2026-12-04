# CYBERANIMA-1, run 10bc: run 10b on the canonical partition (registration text)

**Status: decision (b) of `AMENDMENT_B2_CANONICAL.md` §5, approved by the operator on 4 December 2026. This text is the registration the seal would cover, and it awaits the operator's reading and go-ahead. Not sealed, not triggered, not run.**

## 1. What is registered

Run 10b (`SPEC_RUN10B.md`, sealed on 2 December as `seal10b`) ran on 3 December on the engine's default `hybrid` partition: `run10b_b.json`, `primary_pass: true`, 350 replicates. Run 10bc is the same run on the canonical zone partition (Warp {3, 6}, Time-Circuit {1, 2, 4, 5, 7, 8}; `topology.py`). Its design, seeds, statistics, gates, bookkeeping and rules are those of `SPEC_RUN10B.md`, and none of them changes.

## 2. What changes (new files only; the sealed run 10b files are not edited)

1. `CG_TOPOLOGY: 'canonical'` in the top-level environment of `cyberanima10bc.yml`. The engine reads it at import.
2. `runb10bc_engine.py`, a copy of `runb10b_engine.py` with two changes. It refuses to run unless `topology.MODE == 'canonical'`. Its outputs are `determinism_b10bc.json` and `run10bc_b.json`, and each records `topology`. The run 10b outputs are not overwritten.
3. `cyberanima10bc.yml`, a copy of `cyberanima10b.yml` with the triggers `seal10bc.trigger` and `run10bc.trigger`, the seal directory `seal10bc/`, the bundle `RUN10BC_BUNDLE.json` (schema `CY1_RUN10BC_V1`), which lists this text and `runb10bc_engine.py`, and the outputs above. It is drafted as `run_b/DRAFT_cyberanima10bc.yml` and moves into `.github/workflows/` before the seal.

## 3. What it gates

Step B2 (`AMENDMENT_B2_CANONICAL.md` §5b). The B2 test reads `run10bc_b.json` and refuses unless it records `topology: canonical` and `primary_pass: true`. The hybrid run 10b (`run10b_b.json`) stays on record. It is not the gate for B2, and it is not pooled with run 10bc.

## 4. Reporting

Run 10b (hybrid) and run 10bc (canonical) are reported separately, each with its own result and its own partition. Neither replaces the other.

## 5. Order

1. The operator reads this text and gives the go-ahead.
2. Seal: push `seal10bc.trigger` (RFC 3161 over the bundle; once).
3. Run: push `run10bc.trigger` after the seal is verified. The run takes the form of run 10b's: the gates (`determinism_b10bc.json`), then the test (`run10bc_b.json`).
