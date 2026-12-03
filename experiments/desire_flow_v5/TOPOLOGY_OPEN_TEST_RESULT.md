# Result: opening the Numogram's gates (H-open), seeds 8390–8449

Registered in `TOPOLOGY_OPEN_TEST.md` (commit `97488d49`, before the run). Data: `open_test_8390-8449.jsonl` (60 seeds × 8 cells). Analysis: `analyze_open_test.py`, output `open_test_analysis.txt`. Verdict applied as registered.

## H-open: C7 − C1, novel viable per event

| | Value |
|---|---|
| Open (C7) per event | 0.01523 |
| Orange (C1) per event | 0.00405 |
| Mean difference | +0.01118 |
| 95% bootstrap CI (paired by seed) | [+0.01061, +0.01172] |
| Paired SD | 0.00222 |
| **Verdict (registered rule 1)** | **SUPPORTED** |

The sizing used a proxy SD of 0.00154, giving a target half-width of 0.0004. The observed SD was 0.00222, so the achieved half-width is about 0.00055. The precision target was not met, but the CI lies far above the SESOI band, so the verdict does not depend on it.

## Post-hoc descriptive (same records; not registered tests)

| Cell | Viable per event | Novel per event | Novel viable per event | Distinct outputs | Gates used |
|---|---|---|---|---|---|
| C1 Orange | 0.5223 | 0.0222 | 0.00405 | 288 | 29 |
| C2 Flow alone | 0.4895 | 0.0389 | 0.00123 | 504 | — |
| C7 Open | 0.5232 | 0.1032 | 0.01523 | 1 337 | 50 |

- Viability is unchanged between orange and open (0.522 against 0.523). The gain is not novelty bought with lower viability.
- Distinct outputs rise about 4.6 times, and novel outputs per event about 4.6 times.
- Flow alone is more novel per event than orange (0.0389 against 0.0222) but less viable. Under the sealed criterion, orange's novel viable output is above flow alone.

## What this supports

- Opening the Numogram's gates with its own second-order relations raises novel viable amalgamations per event by about 3.8 times, with viability unchanged.
- The orange topology's bounded repertoire (288 distinct outputs) was a limit on novelty, not a protection of viability.
- This is consistent with the operator's view that the entropy of the processing is too low.

## What this does not establish

- **A balance point.** Only two levels were tested, orange and open. The open level is not a balance; it is larger. Whether an intermediate level is better is not known.
- **Creativity.** Novelty is exact-tuple identity on zone sequences. More exits produce more distinct tuples, so part of the gain may be combinatorial. Whether these outputs are creatively interesting, as opposed to new, is a judgement this test does not measure.
- **The Numogram's own structure.** The open topology is orange plus relations composed from the Numogram's functions. It is not the Numogram as sealed, and the earlier topology test (reversed, −0.00068) used a different contrast.
- **Zone productivity.** Which zones contribute the gain, and whether they are productive in a basic sense, is not analysed here.
