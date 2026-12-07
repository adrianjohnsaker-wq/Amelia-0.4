# Branch 1 results

Confirmatory: `True`; paired seed blocks: 100.

## Registered primary contrast at overflow dose 16

| Outcome | Estimate | 95% interval | Raw p | Holm p |
|---|---:|---:|---:|---:|
| Bitwise MI difference (K/Tikkun − random/Tikkun) | 0.00467 | [-0.01460, 0.02176] | 0.67863 | 0.89280 |
| Restricted repair rounds (K/Tikkun − random/Tikkun) | -0.67000 | [-3.26000, 1.87000] | 0.44640 | 0.89280 |

## First round at 95% bitwise MI, dose 16

| Arm | Round, or `not_reached` |
|---|---:|
| K_tikkun | 1 |
| random_tikkun | 1 |
| K_peeling | 2 |
| random_peeling | 2 |
| K_no_repair | not_reached |
| random_no_repair | not_reached |
| RS | 1 |

## Decoder work at dose 16

| Arm | Mean wall time, seconds | Mean graph symbol updates |
|---|---:|---:|
| K_tikkun | 0.00003700 | 15.81 |
| random_tikkun | 0.00003665 | 15.77 |
| K_peeling | 0.00002589 | 15.81 |
| random_peeling | 0.00002585 | 15.77 |
| K_no_repair | 0.00000417 | 0.0 |
| random_no_repair | 0.00000538 | 0.0 |
| RS | 0.00014536 | not counted for RS |

Unresolved graph decodes receive the registered restricted 64-sweep time and remain unsuccessful. Bitwise MI is the mean mutual information of the 80 corresponding bit pairs, not joint 80-bit MI. Wall time is descriptive within this workflow run. See `summary.json` and `trials.csv` for all arms, doses, and diagnostics.
