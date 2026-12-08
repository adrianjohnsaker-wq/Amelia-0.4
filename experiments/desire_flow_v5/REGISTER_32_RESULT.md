# Register 32 result: Numogram gate transform (CANON vs NOTRANSFER)

Registered in `REGISTER_31_32_NUMOGRAM.md`. Seeds 18 710–19 009 (n = 300), all six chunks complete (600 rows, `v11_chunks/register32_*.jsonl`, joined as `register32_joined.jsonl`). Analysis output: `analysis_32.txt`. Paired by seed; percentile bootstrap, B = 10 000, `random.Random(12345)`; two-sided 97.5%.

## Verdicts

| Primary | Contrast | Mean | 97.5% CI | Verdict |
|---|---|---|---|---|
| P1 novel viable per event | CANON − NOTRANSFER | +0.000003 | [−0.000005, +0.000010] | NOT DISTINGUISHED |
| P2 viable per event | CANON − NOTRANSFER | −0.003411 | [−0.009967, −0.000566] | DIFFERS (negative) |

- **P1:** The gate transform does not change novel viable output per event at this n.
- **P2:** The gate transform lowers the rate of viable outputs. CANON produces fewer viable outputs per event than NOTRANSFER, and the interval excludes zero. This is a registered, significant difference in the negative direction, and it is the only primary in Registers 31–32 that differs.

The transform effect on viability is small in absolute terms, and the interval's upper bound is close to zero (−0.0006). It should be read as a modest effect, not a large one.

## Arm summaries

| Arm | Novel viable per event | Novel viable per run | Seeds with ≥1 novel viable | Canonical Warp class closed |
|---|---|---|---|---|
| CANON | 0.000088 | 1.14 | 127 / 300 | 300 / 300 |
| NOTRANSFER | 0.000085 | 1.11 | 123 / 300 | 300 / 300 |

Novel viable output is again rare: about one novel viable output per run in both arms.

## Descriptive: where novel viable steps happen (not primaries)

Shares over `nv_steps`:

| Arm | Plex | Warp | Time-Circuit | Dwell | Chronodemon | Amphidemon | Xenodemon | Syzygy share of cross |
|---|---|---|---|---|---|---|---|---|
| CANON | 0.385 | 0.230 | 0.385 | 0.650 | 0.173 | 0.045 | 0.068 | 0.487 |
| NOTRANSFER | 0.387 | 0.244 | 0.370 | 0.665 | 0.157 | 0.040 | 0.069 | 0.478 |

Over all steps, CANON and NOTRANSFER are nearly identical (Warp 0.099 vs 0.096; dwell 0.306 vs 0.309; syzygy share of cross 0.504 vs 0.500). The transform changes the viability rate, but it barely changes where the flow goes.

## Departures

None recorded for this register. The chunks were run in the registered order, all were complete at 100 rows, and the analysis was run as specified.

## Interpretation (within the registration's limits)

- Removing the gate transform does not change novel viable output, but it does raise the rate of viable output. In this substrate, the transform reduces viability.
- The mechanism is not visible in the route shares: routes are almost the same with and without the transform. The effect operates on which outputs pass the viability test, not on where the walk goes. This is a description of the observed numbers, not a demonstrated mechanism.
- Both arms keep the canonical Warp class closed, so this register isolates the transform from topology. The Warp trap is present in both arms here.

No claim about the Numogram causing creativity follows from this register. A negative effect of the transform on viability shows that the transform does matter for one measure. It does not show that the transform is good or bad for creativity.
