AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# Material collapse actuator v2: DigitWorld r7 development calibration

**Classification:** development calibration only; the source remains a virtual ecology.

A clamp repeatedly zeros the two resource pools in the baseline-dominant zone’s Numogram syzygy pair, before native actions in either zone. Pulse and natural controls are matched to the same elapsed time; every condition receives an eight-unit release and recovery window.

## Conditions

| Condition | Post-stress living | Pair population | Pair share | Clamp events | Infection events | Vector infection events |
|---|---:|---:|---:|---:|---:|---:|
| natural_2 | 50.917 | 30.583 | 0.6071 | 0.0 | 3.46 | 1.50 |
| pulse_2 | 51.000 | 30.625 | 0.6069 | 0.0 | 3.46 | 1.54 |
| clamp_2 | 50.875 | 30.458 | 0.6044 | 20.5 | 3.54 | 1.54 |
| natural_4 | 51.333 | 31.958 | 0.6273 | 0.0 | 7.29 | 2.83 |
| clamp_4 | 51.042 | 31.333 | 0.6177 | 42.5 | 7.96 | 3.12 |
| natural_8 | 52.083 | 32.292 | 0.6189 | 0.0 | 14.71 | 5.62 |
| clamp_8 | 51.000 | 31.250 | 0.6106 | 86.4 | 16.21 | 6.96 |

## Paired contrasts against time-matched natural drift

| Treated condition | Δ living after stress | Δ pair population after stress | Δ pair share after stress | Δ pair population after recovery |
|---|---:|---:|---:|---:|
| pulse_2 | 0.083 [0.000, 0.250] | 0.042 [0.000, 0.125] | -0.000 [-0.001, 0.000] | -0.250 [-1.083, 0.458] |
| clamp_2 | -0.042 [-0.167, 0.083] | -0.125 [-0.375, 0.042] | -0.003 [-0.007, 0.001] | -0.958 [-2.000, -0.042] |
| clamp_4 | -0.292 [-0.958, 0.208] | -0.625 [-1.250, -0.125] | -0.010 [-0.021, -0.001] | -1.708 [-3.042, -0.375] |
| clamp_8 | -1.083 [-2.250, 0.042] | -1.042 [-1.833, -0.292] | -0.008 [-0.022, 0.005] | -2.792 [-4.417, -1.333] |

## Registered gate and scope

**Actuator gate:** passed.
This is a deliberately engineered stress to the virtual source’s material boundary. Infection and vector-infection counts are simulator events; they do not establish biological virulence. This run does not test the AQ/Numogram closed loop, independent source families, physical reality, or the full AIM.

All intervals are descriptive paired-by-seed bootstrap intervals. The seed block, not repeated time points, is the unit of inference.
