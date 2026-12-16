### Table R1. Survival to t = 300 (96 seeds per cell, cap 1,500) and the transition

| S | canonical | random closed | random open |
|---|---|---|---|
| 0.8 | 0.00 | 0.00 | 0.03 |
| 0.9 | 0.02 | 0.01 | 0.38 |
| 1.0 | 0.20 | 0.11 | 0.89 |
| 1.1 | 0.42 | 0.29 | 0.97 |
| 1.2 | 0.47 | 0.50 | 1.00 |
| 1.3 | 0.65 | 0.72 | 1.00 |
| 1.4 | 0.74 | 0.70 | 1.00 |
| 1.5 | 0.88 | 0.77 | 1.00 |
| 1.6 | 0.98 | 0.83 | 1.00 |
| 1.7 | 1.00 | 0.95 | 1.00 |
| 1.8 | 1.00 | 0.90 | 1.00 |
| 1.9 | 0.99 | 0.94 | 1.00 |
| 2.0 | 0.99 | 0.99 | 1.00 |
| 2.5 | 1.00 | 1.00 | 1.00 |
| 3.0 | 1.00 | 1.00 | 1.00 |

| | canonical | random closed | random open |
|---|---|---|---|
| S50 [95%] | 1.22 [1.10, 1.25] | 1.20 [1.16, 1.24] | 0.92 [0.91, 0.94] |
| S10 to S90 (width) | 0.94 to 1.52 (0.58) | 0.99 to 1.68 (0.69) | 0.82 to 1.02 (0.20) |

### Table R2. Registered claims (two-sided, Holm at 0.05 over five)

| Claim | Estimate [95%] | p | Holm threshold | Supported |
|---|---|---|---|---|
| C1: S50 closed minus open | +0.276 [+0.236, +0.316] | 0.0001 | 0.0100 | yes |
| C2: S50 canonical minus closed | +0.018 [-0.084, +0.064] | 0.6897 | 0.0500 | no |
| P_canonical: nu(S*=1.5) minus nu(S_top=3.0), per birth | -0.243 [-0.314, -0.170] | 0.0001 | 0.0125 | yes (monotone) |
| P_closed: nu(S*=1.6) minus nu(S_top=3.0), per birth | -0.178 [-0.293, -0.070] | 0.0011 | 0.0250 | yes (monotone) |
| P_open: nu(S*=1.0) minus nu(S_top=3.0), per birth | -0.680 [-0.722, -0.635] | 0.0001 | 0.0167 | yes (monotone) |

### Table R3. Persisting innovations per birth (all surviving worlds, 96 seeds, cap 1,500); worlds that came within 5% of the cap in brackets

| S | canonical | random closed | random open |
|---|---|---|---|
| 0.8 | - | - | 0.000 |
| 0.9 | 0.000 | 0.000 | 0.001 |
| 1.0 | 0.007 | 0.009 | 0.017 |
| 1.1 | 0.025 | 0.009 | 0.054 |
| 1.2 | 0.018 | 0.040 | 0.115 |
| 1.3 | 0.035 | 0.068 | 0.202 |
| 1.4 | 0.024 | 0.062 | 0.264 |
| 1.5 | 0.086 | 0.096 | 0.337 |
| 1.6 | 0.137 | 0.194 | 0.342 |
| 1.7 | 0.147 | 0.105 | 0.396 |
| 1.8 | 0.165 | 0.216 | 0.442 |
| 1.9 | 0.172 | 0.183 | 0.488 |
| 2.0 | 0.210 | 0.204 | 0.533 |
| 2.5 | 0.292 (2) | 0.339 (5) | 0.620 (3) |
| 3.0 | 0.367 (18) | 0.385 (13) | 0.712 (14) |

### Table R4. Secondary: split-sample contrast per living agent, and the cap-180 comparison

| Arm | per living agent: D [95%] (S*, S_top) | cap 180: S50 [95%] | cap 180: nu per birth at S = 1.5 / 3.0 |
|---|---|---|---|
| canonical | -0.202 [-0.234, -0.171] (1.1, 3.0) | 1.22 [1.15, 1.25] | 0.015 / 0.037 |
| random closed | -0.080 [-0.155, -0.007] (1.6, 3.0) | 1.22 [1.17, 1.24] | 0.016 / 0.028 |
| random open | -0.368 [-0.394, -0.341] (1.0, 3.0) | 0.92 [0.91, 0.94] | 0.124 / 0.194 |

Cap 180: C1 +0.292 [+0.247, +0.326]; C2 +0.003 [-0.074, +0.050].
