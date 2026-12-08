# Result: Registration 26 (does the stream's novelty come through the Numogram?)

Registration: `REGISTER_26_STREAM_CHANNELS.md`, sealed at commit `fadf5585`. Fresh seeds 16710–17009 (n = 300, six arms, 1 800 runs). Analyser `analyze_register26.py`, run unchanged. Output `analysis_register26.txt`. Joined data `register26_16710-17009.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run26.py`, under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk 300 rows, committed only when complete. No chunk was rerun.
- **No registered test was changed.** No seed was excluded.
- **Disclosed before sealing:** `flow23` reproduces `flow22` exactly at default switches (seed 8100). The arms were executed once on seed 8100 to confirm they run; no outcome from that smoke test was used.

## Registered verdicts (novel viable output per event, 98.75%)

| Primary | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| P1. Stream effect without the Numogram: NONE_STREAM − NONE_OFF | +0.052932 | [+0.052166, +0.053712] | DIFFERS (positive) |
| P2. Stream effect with routing: ROUTE_STREAM − ROUTE_OFF | +0.030809 | [+0.030305, +0.031307] | DIFFERS (positive) |
| P3. Walk-channel contribution: ROUTE_STREAM − WALK_OFF | +0.032343 | [+0.031827, +0.032857] | DIFFERS (positive) — see caveat |
| P4. Tie-break-channel contribution: ROUTE_STREAM − TIE_OFF | −0.001463 | [−0.001922, −0.001015] | DIFFERS (negative) |

## Reading, as fixed in advance

- **P1 DIFFERS positive.** The stream raises novelty with no routing at all. **The stream's novelty does not come through the Numogram.** The effect is about 39 times the no-stream baseline (0.0014 to 0.054), and it is larger than the effect with routing (P2).
- **P2 DIFFERS positive, and smaller than P1.** Routing does not create the stream's novelty. With routing on, the stream's effect is 0.031, against 0.053 without it. **Routing lowers the stream-driven novelty** (the same direction as Registers 21–22 and 24, now for stream-driven output).
- **P4 DIFFERS negative (small).** The tie-break channel contributes a small negative amount, about −0.0015. The route tie-break on the stream's record slightly reduces novelty, and it is about 5% of the stream effect.
- **P3 is not a clean isolate. See the caveat below.**

## Caveat on the walk-off arm (P3)

WALK_OFF stops the walk reading W_p, but routing still reads it. The result is a different regime, not the stream with one channel removed: viable output falls to 0.126 per event (from 0.963), and mean output length rises to 5.72 (from 4.11). Routes then follow stream-heavy gates that desire has not endorsed, so outputs become long and mostly unviable. P3 therefore measures a change in the balance between endorsement and the record, not only the walk channel. It is reported as registered, and it does not isolate the walk channel cleanly.

The conclusion does not rest on P3. P1 and P2 do not depend on any switched arm.

## Arm summaries (mean over 300 seeds)

| Arm | Events per run | Viable per event | Novel viable per event | Distinct outputs per run | Mean length |
|---|---|---|---|---|---|
| NONE_OFF (raw walk) | 12 958.1 | 0.49740 | 0.00140 | 513.2 | 4.0000 |
| NONE_STREAM (raw walk, stream) | 12 958.1 | 0.53459 | 0.05433 | 3 560.4 | 4.0000 |
| ROUTE_OFF | 12 958.1 | 0.90380 | 0.00204 | 141.8 | 4.0070 |
| ROUTE_STREAM (full model) | 12 958.1 | 0.96265 | 0.03285 | 670.7 | 4.1073 |
| WALK_OFF | 12 958.1 | 0.12630 | 0.00051 | 450.6 | 5.7240 |
| TIE_OFF | 12 958.1 | 0.96312 | 0.03432 | 694.9 | 4.1074 |

Events are identical across all six arms in every seed (300 of 300), as expected: intensity does not depend on the record.

## Descriptive (not tested)

- **Readback ρ (ROUTE_STREAM):** mean −0.015, 97.5% interval [−0.060, +0.032]. The routed record does not track the stream's origin distribution across zones, consistent with Register 25.
- **Viability with the stream and no routing:** viable output stays near half (0.53), against 0.50 without the stream. The novelty is mostly unviable-to-viable-novel output from a walk that now visits many more tuples (3 560 distinct per run).

## What this establishes

1. The novelty that the stream produces does not depend on the Numogram. It appears in the raw walk.
2. Routing through the Numogram reduces the stream's novelty, and it raises viability (0.53 to 0.96).
3. The route tie-break on the record is a small negative contributor.
4. Which channel carries the stream's novelty within the routed model is not cleanly isolated by P3, because the walk-off switch also changes routing's regime.

## Limits

- One stream rate and one cell distribution (p = 0.1, uniform cells, κ = 1.0).
- The switches are diagnostics of this model, not alternative models.
- One substrate: v5 parameters, v6 rule.
