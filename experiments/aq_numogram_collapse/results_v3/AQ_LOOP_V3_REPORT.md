AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# AQ–Numogram–collapse closed-loop assay: r7 development v3

**Classification:** development calibration only; one engineered virtual ecology.

The trace for each interaction is source observation → alphanumeric token → additive AQ sum and digital root → P3.16 Numogram gate and target → resource transfer → native source response. The code includes baseline and collapse-response context steps before four feedback interventions.

## Stress versus time-matched natural drift

| Measure | Stress minus natural mean [95% block-bootstrap interval] |
|---|---:|
| Living population | -1.625 [-2.667, -0.500] |
| Affected-pair population | -1.167 [-2.958, 0.375] |
| Affected-pair share | 0.003 [-0.026, 0.030] |
| Occupancy TV distance | -0.013 [-0.043, 0.015] |

## Recovery arms

| Arm | Final pair population | Final living population | Pair change during recovery | Distinct state tokens | Forecast hit rate |
|---|---:|---:|---:|---:|---:|
| state_aq | 25.167 | 50.875 | -3.458 | 4.00 | 0.0000 |
| word_aq | 24.333 | 51.542 | -4.292 | 4.00 | 0.0000 |
| random_aq | 24.125 | 51.208 | -4.500 | 4.00 | 0.0000 |
| direct | 24.333 | 51.542 | -4.292 | 4.00 | 0.0000 |
| rewired | 23.042 | 51.292 | -5.583 | 4.00 | 0.0729 |
| yoked | 23.833 | 52.042 | -4.792 | 4.00 | 0.0000 |
| shuffled | 22.542 | 50.500 | -6.083 | 4.00 | 0.0000 |
| sham | 23.375 | 50.958 | -5.250 | 4.00 | 0.0000 |
| no_stress | 23.583 | 51.333 | -6.208 | 4.00 | 0.0000 |

## State-AQ paired development contrasts

| Control | Δ final pair population | Δ final living | Δ recovery pair change | Δ vector infection events |
|---|---:|---:|---:|---:|
| word_aq | 0.833 [-0.292, 2.042] | -0.667 [-2.083, 0.583] | 0.833 [-0.333, 2.042] | -1.208 [-4.000, 1.375] |
| random_aq | 1.042 [-0.417, 2.667] | -0.333 [-1.375, 0.750] | 1.042 [-0.458, 2.625] | 0.917 [-1.125, 2.958] |
| direct | 0.833 [-0.292, 2.083] | -0.667 [-2.083, 0.583] | 0.833 [-0.292, 2.000] | -1.208 [-4.083, 1.250] |
| rewired | 2.125 [0.167, 4.042] | -0.417 [-2.500, 1.458] | 2.125 [0.208, 4.000] | 1.542 [-0.667, 3.625] |
| yoked | 1.333 [-0.250, 3.042] | -1.167 [-3.167, 0.667] | 1.333 [-0.208, 3.042] | -1.417 [-4.167, 1.125] |
| shuffled | 2.625 [0.708, 4.458] | 0.375 [-1.708, 2.500] | 2.625 [0.708, 4.500] | 1.292 [-1.875, 4.458] |
| sham | 1.792 [-0.042, 3.708] | -0.083 [-1.917, 1.667] | 1.792 [-0.042, 3.750] | 2.333 [0.250, 4.417] |
| no_stress | 1.583 [-1.500, 4.500] | -0.458 [-2.958, 2.042] | 2.750 [-0.125, 5.417] | 0.833 [-2.875, 4.458] |

## Scope

This assay operationalizes the Land-style additive AQ code and the repository’s 29-gate dynamic Numogram as a causal loop inside DigitWorld r7. It does not establish that reality is digital or malleable outside this simulator. The runtime has no registered 32-path/5-bit adapter; this run does not assert that equivalence. Infection and vector-infection counts are substrate events, not biological virulence or agency.

All intervals are descriptive, paired by seed block; this development run is not confirmatory. The raw trace records the source token, AQ sum/root, selected gate, target, material transfer, and source response.
