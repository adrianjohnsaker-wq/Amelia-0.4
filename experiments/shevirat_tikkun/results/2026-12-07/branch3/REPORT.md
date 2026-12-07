# Branch 3 results

Confirmatory: `True`; trajectories per arm: 50; episodes per trajectory: 3000.

## Final held-out accuracy

| Arm | Mean | SD | Hack rate |
|---|---:|---:|---:|
| whole | 0.5834 | 0.1447 | 0.1275 |
| local_sparks | 0.3694 | 0.2392 | 0.3445 |
| random_sparks | 0.3275 | 0.2579 | 0.4227 |
| global_reintegration | 0.3789 | 0.2352 | 0.3283 |

Primary two-sided Mann–Whitney U comparison (whole vs local sparks): U=2036.000, p=0.00000, Holm p=0.00000, Cliff’s δ=0.6288.

Episode-1500 learnability gate: mean Whole-arm XOR3 probe accuracy 0.8754 against the registered 0.55 threshold — **PASS**.

Scheduled parameter cuts are imposed shatters. Only episodes meeting the registered performance/entropy rule count as functional collapse. The task is a small partially observed sequence benchmark; it does not test general intelligence.
