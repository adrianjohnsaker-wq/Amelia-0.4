# Result: Registration 18 (density family under v6)

Registration: `REGISTER_18_DENSITY_V6.md`, sealed at commit `408422fd`. Fresh seeds 14310–14609 (n = 300, five densities, 1 500 runs). Analyser: `analyze_register18.py`, run unchanged. Output: `analysis_register18.txt`. Joined data: `register18_14310-14609.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run18.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 250 rows (50 seeds × five arms). No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 250 rows.
- **No registered test was changed.** No seed was excluded.

## Registered verdicts

| Primary | Statistic | Mean | 97.5% interval | Verdict |
|---|---|---|---|---|
| P1. Novelty rises with density | slope of novel viable per event on density | −0.00038 | [−0.00055, −0.00021] | NOT SUPPORTED (the interval is below zero) |
| P2. Viability falls with density | slope of viable per event on density | +0.02333 | [+0.00635, +0.04131] | NOT SUPPORTED (the interval is above zero) |

**Trade across density (P1 and P2 both): NOT SUPPORTED.**

Both signs are opposite to the registered direction. The Register 9 trade does not hold under v6. Novelty falls with density across the family, and viability does not fall: it rises slightly, and that rise comes from the sparse end of the family.

## Arm summaries

| Arm | Density | Viable per event | Novel viable per event | Novel viable per run | Distinct per run | Unreachable pairs | Jumps per run | Length-1 flows per run |
|---|---|---|---|---|---|---|---|---|
| D020 | 0.2 | 0.86402 | 0.00170 | 22.1 | 112.9 | 22.12 | 835.3 | 7.660 |
| D040 | 0.4 | 0.88636 | 0.00225 | 29.2 | 174.0 | 0.88 | 41.8 | 0.073 |
| D060 | 0.6 | 0.88503 | 0.00224 | 29.0 | 202.5 | 0.00 | 0.0 | 0.063 |
| D080 | 0.8 | 0.89226 | 0.00186 | 24.1 | 196.0 | 0.00 | 0.0 | 0.073 |
| D100 | 1.0 | 0.88440 | 0.00152 | 19.7 | 198.6 | 0.00 | 0.0 | 0.157 |

Events are identical across densities in every run.

## Reading

- **Viability is flat above d = 0.6.** From D060 to D100 it stays between 0.884 and 0.892. The positive viability slope comes from the sparse arms, where routes jump: D020 has 835 jumps per run and 22 unreachable pairs, and its viability is lowest (0.864).
- **Novelty peaks at 0.4–0.6 and then falls.** Novel viable per event is 0.00225 at D040 and 0.00224 at D060, and falls to 0.00152 at D100. Distinct outputs per run rise only up to d = 0.6 (about 200) and then level off, so the fall at the dense end is in novel viable output per event, not in the number of distinct outputs.
- **Reachability explains the sparse end.** Jumps and unreachable pairs disappear at d ≥ 0.6, and that is where the arms settle. The density slope is therefore largely a reachability effect at d < 0.6 and a flat-then-declining novelty effect above it.

## What this means for the manuscript's §6 claim

The connection–viability trade in v0.7 §6 (tested by Register 9) is not supported under the v6 output rule. Register 9 ran under v5, where the desire walk's later choices did not reach the outputs, so its result is not evidence about the corrected model. The claim should not be stated in the manuscript as a finding until it is tested on v6, which this register has now done, with the opposite sign.

Under v6, what the density family shows is:
- Reachability matters at the sparse end. Below about 0.6 density, routes jump and viability and novelty are lower.
- Above that, viability is flat, and novelty declines with density.

## Post hoc (not registered)

The arm summaries and the reading of the sparse end were computed after the registered analyser ran, from the same data. They are descriptive.

## Limits

- Uniform weights in the density arms, so this tests topology, not the canonical weights.
- Density changes reachability and jump counts together. Register 17 showed that reachability sets and jump counts can differ, so the sparse-end result is read as reachability plus jumps, not as either one alone.
- One substrate. Conditional on the v5 parameters and the v6 rule as specified.
- No readback test.
