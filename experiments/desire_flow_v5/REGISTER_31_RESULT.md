# Register 31 result: Numogram topology (CANON vs REWIRE)

Registered in `REGISTER_31_32_NUMOGRAM.md`. Seeds 18 410–18 709 (n = 300), all six chunks complete (600 rows, `v11_chunks/register31_*.jsonl`, joined as `register31_joined.jsonl`). Analysis output: `analysis_31.txt`. Paired by seed; percentile bootstrap, B = 10 000, `random.Random(12345)`; two-sided 97.5%.

## Verdicts

| Primary | Contrast | Mean | 97.5% CI | Verdict |
|---|---|---|---|---|
| P1 novel viable per event | CANON − REWIRE | −0.000010 | [−0.000031, +0.000012] | NOT DISTINGUISHED |
| P2 viable per event | CANON − REWIRE | −0.002137 | [−0.032041, +0.028333] | NOT DISTINGUISHED |

Neither primary separates the canonical topology from the degree-preserving rewired topology at this n. The P2 interval is wide, so this is not evidence of equivalence either.

## Arm summaries

| Arm | Novel viable per event | Novel viable per run | Seeds with ≥1 novel viable | Canonical Warp class closed |
|---|---|---|---|---|
| CANON | 0.000076 | 0.99 | 131 / 300 | 300 / 300 |
| REWIRE | 0.000087 | 1.12 | 144 / 300 | 1 / 300 |

Novel viable output is rare in both arms: about one novel viable output per run.

## Descriptive: where novel viable steps happen (not primaries)

Shares over steps that produced a novel viable output (`nv_steps`):

| Arm | Plex | Warp | Time-Circuit | Dwell | Chronodemon | Amphidemon | Xenodemon | Syzygy share of cross |
|---|---|---|---|---|---|---|---|---|
| CANON | 0.394 | 0.200 | 0.406 | 0.586 | 0.246 | 0.040 | 0.063 | 0.500 |
| REWIRE | 0.345 | 0.257 | 0.398 | 0.600 | 0.168 | 0.123 | 0.010 | 0.104 |

Over all steps (`all_steps`), CANON's syzygy share of crossings is 0.519 and REWIRE's is 0.109. The rewired graph shifts crossings away from syzygy transitions and toward amphidemon classes. Most novel viable steps in both arms are dwells (gated self-loops).

## Departures

1. **REWIRE does not always remove the Warp class.** The registration said that in all 20 rewired graphs checked (seeds 18 410–18 429), no closed Warp class remains. In the full run, 1 of 300 rewired graphs still has a closed Warp class. The 20-graph check was a sample, and it did not cover the full set. The rewiring is therefore not a complete removal of the trap in every seed. This affects the interpretation below only slightly, because 299 of 300 REWIRE graphs have no trap.
2. The rewiring is one construction (degree-preserving double-edge swaps, `rewire.py`). Other nulls were not tested, as stated in the limits.

## Interpretation (within the registration's limits)

- Under this topology null, the Numogram's specific gate structure does not change the rate of novel viable output per event, at this scale.
- The REWIRE confound stands: removing the Warp trap and changing the topology are the same manipulation here. A null result does not show that the Warp trap is irrelevant, and a non-result cannot separate the trap from arrangement.
- The descriptive shares show that the canonical graph routes novel viable flow through syzygy crossings much more than the rewired graph does. That is a description of where flow goes, not a causal claim about creativity.

No claim about the Numogram causing creativity follows from this register.
