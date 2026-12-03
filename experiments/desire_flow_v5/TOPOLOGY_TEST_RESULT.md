# Result: Numogram-specific topology test (H2), seeds 8330–8389

Registered in `TOPOLOGY_TEST.md` (commit `136b990f`, before any run). Data: `topology_test_8330-8389.jsonl` (60 seeds × 7 cells). Analysis: `analyze_topology_test.py`, output `topology_test_analysis.txt`. Decision rules applied as registered.

## H2: C1 − C5, novel viable per event

| | Value |
|---|---|
| Mean difference (C1 − C5) | −0.00068 |
| 95% bootstrap CI (paired by seed, 10 000 resamples) | [−0.00102, −0.00034] |
| Verdict (registered rule 2) | **REVERSED** |

The CI lies entirely below zero and the SESOI band (±0.0004) is exceeded, so the registered verdict is reversed, not equivalent or inconclusive. The shuffled topology produces about 0.00068 more novel viable amalgamations per event than the Numogram, which is about 18% of the Numogram's rate (0.00379).

## Descriptive (not tested)

| Contrast or cell | Value (per event) | 95% CI |
|---|---|---|
| C1 − C2, processing effect | +0.00233 | [+0.00198, +0.00267] |
| C1 − C6, random processing | +0.00024 | [−0.00016, +0.00065] |
| C5 − C6, shuffled − random | +0.00092 | [+0.00052, +0.00132] |
| C1 mean | 0.00379 | |
| C2 mean (flow alone) | 0.00146 | |
| C5 mean (shuffled) | 0.00447 | |
| C6 mean (random) | 0.00355 | |

The processing effect replicates on new seeds: +0.00233 here, against +0.00279 in the confirmatory run.

## What this supports

- Processing adds novel viable amalgamations to desire's flow, and this replicates.
- The Numogram's specific gate arrangement does not add novelty over a degree-preserving shuffle of the same gates. On these seeds it adds less.
- Random processing is not clearly different from the Numogram (C1 − C6 includes zero).

## What this does not support

- That the Numogram's topology is the source of novelty. The registered test finds the opposite direction.
- That the reversal shows why. Candidate explanations, for example that the Numogram concentrates routing onto few gates (7 of 29 in a standalone walk, noted in `REGISTRATION.md`), have not been tested and are not findings.

## Combined with the confirmatory run

The post-hoc confirmatory contrast was −0.00031 (CI [−0.00073, +0.00012], seeds 8200–8249), which included zero. The new registered test is −0.00068 (CI excludes zero). Both point the same way. The confirmatory contrast was not registered as a test of this direction, so the registered result on its own is the one reported here.
