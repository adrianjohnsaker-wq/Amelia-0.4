# Result: Registration 16 (v6 baseline)

Registration: `REGISTER_16_V6_BASELINE.md`, sealed at commit `360ab585`. Fresh seeds 13710–14009 (n = 300, three arms, 900 runs). Analyser: `analyze_register16.py`, run unchanged. Output: `analysis_register16.txt`. Joined data: `register16_13710-14009.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run16.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 150 rows. No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 150 rows.
- **No registered test was changed.** No seed was excluded.

## Registered verdicts

Four contrasts, each at 98.75%, paired by seed.

| Contrast | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| C1. Novel viable per event, CANON − NONE | +0.000638 | [+0.000458, +0.000821] | DIFFERS (positive) |
| C2. Viable per event, CANON − NONE | +0.404889 | [+0.377478, +0.432254] | DIFFERS (positive) |
| C3. Novel viable per event, SHUF − CANON | +0.000229 | [+0.000040, +0.000417] | DIFFERS (positive) |
| C4. Viable per event, SHUF − CANON | −0.029760 | [−0.042331, −0.017038] | DIFFERS (negative) |

**Q1 (processing adds novel viable output).** Under v6, processing adds novel viable output: C1 is positive. It also raises viable output by about 0.40 per event (C2), so the increase in novelty comes with a large increase in viability.

**Q2 (canonical against shuffled).** The shuffle gives more novel viable output (C3) and less viable output (C4). This is the same direction as the v5 claim (§5.2, R1b and R13). The magnitudes differ from v5, and the comparison is confounded by reachability (see Limits).

## Arm summaries

| Arm | Events per run | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run |
|---|---|---|---|---|---|
| NONE | 12 954.4 | 0.49462 | 0.00139 | 18.1 | 509.8 |
| CANON | 12 954.4 | 0.89951 | 0.00203 | 26.3 | 146.1 |
| SHUF | 12 954.4 | 0.86975 | 0.00226 | 29.3 | 149.3 |

Events are identical across arms in every run, as expected.

## Checks and descriptive readings (not tested)

- **Jumps and reachability.** CANON makes 68.3 non-gated jumps per run, and every run has at least one. SHUF makes 0.06 jumps per run, and one run in 300 has any. The canonical gates leave 16 of 90 ordered zone pairs unreachable, while the shuffled gates almost always connect them all. The Q2 contrasts therefore compare arrangements that differ in reachability as well as in arrangement.
- **Flow length and length-1 flows.** Mean flow length is 4.01 in CANON and 4.01 in SHUF. Length-1 flows (all four targets equal, viable vacuously) occur 0.51 times per run in CANON and 0.04 in SHUF.
- **Gate steps.** About 38 900 per run in CANON and 38 970 in SHUF.
- **Novel viable per 1 000 steps.** NONE 0.903, CANON 1.315, SHUF 1.463. Per step, the processing gain is about 46%, which is smaller than the per-event gain because the per-event rate uses the same denominator.
- **Distinct outputs.** Routing lowers the number of distinct outputs per run (NONE 510, CANON 146), so most of the viable output under routing repeats earlier tuples.

## Post hoc (not registered)

The per-step novelty figures, the length-1 counts and the distinct-output counts above were computed after the registered analyser ran, from the same data. They are descriptive.

## Limits

- The Q2 contrasts are confounded with reachability, as above. They do not show that arrangement alone produces the difference.
- The tie-break in route choice uses W_p, so routes depend on each run's history.
- Results are for one substrate, the v5 parameters, and the v6 rule as specified in `SPEC_v6_ROUTING.md`.
- The baseline does not test readback. That is the next step.
