# Result: Registration 17 (reachability control, v6)

Registration: `REGISTER_17_REACHABILITY_CONTROL.md`, sealed at commit `8ebfcd65`. Fresh seeds 14010–14309 (n = 300, three arms, 900 runs). Analyser: `analyze_register17.py`, run unchanged. Output: `analysis_register17.txt`. Joined data: `register17_14010-14309.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run17.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 150 rows.
- **Reachability matched as sealed.** In all 300 runs the reachability-matched shuffle (SHUFR) has the same 16 unreachable ordered pairs as the canonical gates.
- **No registered test was changed.**

## Registered verdicts

| Contrast | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| C5. Novel viable per event, SHUFR − CANON | −0.000029 | [−0.000191, +0.000131] | NOT DISTINGUISHED |
| C6. Viable per event, SHUFR − CANON | +0.004438 | [−0.007464, +0.016695] | NOT DISTINGUISHED |
| C7. Novel viable per event, SHUFR − SHUF | −0.000280 | [−0.000449, −0.000105] | DIFFERS (negative) |
| C8. Viable per event, SHUFR − SHUF | +0.024063 | [+0.011372, +0.036627] | DIFFERS (positive) |

**Reading.** With reachability matched, the arrangement contrast of Register 16 (C3, C4) is not distinguished from zero. The shuffled arrangement and the canonical arrangement give the same novelty and viability at this resolution. The difference Register 16 reported is therefore a difference in reachability: the connected shuffle has no unreachable pairs, and the matched shuffle, like the canonical gates, has 16.

C7 and C8 show the same reachability effect from the other side. Against the connected shuffle, the matched shuffle has slightly less novelty and more viability.

**What this does not show.** "Not distinguished" is not equivalence. C5's interval is narrow (about ±0.0002 per event), so any arrangement effect on novelty is small. C6's interval is wide (about −0.7 to +1.7 points per event), so the arrangement effect on viability is only bounded, not shown to be zero.

## Arm summaries

| Arm | Unreachable pairs | Jumps per run | Runs with any jump | Viable per event | Novel viable per event | Novel viable per run | Distinct per run |
|---|---|---|---|---|---|---|---|
| CANON | 16 | 80.6 | 300 of 300 | 0.89675 | 0.00195 | 25.3 | 143.3 |
| SHUFR | 16 | 63.9 | 300 of 300 | 0.90118 | 0.00192 | 24.9 | 142.2 |
| SHUF | 0.05 (min 0, max 16) | 0.26 | 1 of 300 | 0.87712 | 0.00220 | 28.5 | 148.1 |

Events are identical across arms in every run.

## Checks and descriptive readings (not tested)

- **Reachability matched.** Unreachable pairs equal CANON's in all 300 runs for SHUFR.
- **Jump counts are not matched.** Although the reachable sets are identical, SHUFR jumps 63.9 times per run and CANON 80.6. The jump count depends on which desire targets fall on unreachable pairs, and the matched shuffle changes which targets those are. Jump frequency is therefore not a pure function of the reachable set. This is a limit of the control, and it is reported rather than adjusted for.
- **Flow length and length-1 flows.** Mean flow length is about 4.01 in all three arms. Length-1 flows: CANON 0.31 per run, SHUFR 0.28, SHUF 0.05.

## Post hoc (not registered)

The arm summaries and the jump counts were computed after the registered analyser ran, from the same data. They are descriptive.

## What this means for the manuscript's arrangement claim

Under v6, the claim that the shuffle raises novelty and lowers viability (v5 §5.2, R1b and R13) is not supported as an arrangement effect. The Register 16 result is explained by reachability. The arrangement claim needs a new formulation before it is written into the paper.

## Limits

- One reachability-matched construction (exact canonical reachable set, degrees preserved). Other matched constructions are not tested.
- The control matches reachable sets, not jump frequencies (63.9 against 80.6).
- Conditional on the v5 parameters and the v6 rule as specified.
- No readback test.
