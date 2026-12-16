# SOLAR-1 results

Registered in `REGISTRATION.md`, sealed in commit `03dc3103` (SHA-256 of every frozen file in `SEALED_REGISTRATION_SHA.txt`).
Cohort run 16 December 2026 after the seal: 3 graph arms x 15 values of S x 96 seeds (186000001 to 186000096), cap 1,500, horizon 300, g = 0.15 native.
Analysed with the sealed `analyse.py`, unchanged. Raw results (xz JSON): `results/solar1_cap1500.json.xz` SHA-256 `29bfe3e801bbd117…`; cap-180 secondary `results/solar1_cap180.json.xz` SHA-256 `2125aa162220eabf…`.
The record is a public GitHub commit, not an RFC 3161 timestamp.

## Verdict

* **Q1, a sharp transition that the furnace's wiring moves: supported (C1).** Opening one Warp exit lowers the influx needed for 50% survival from S = 1.20 to S = 0.92 (difference +0.276, 95% interval 0.236 to 0.316) and narrows the S10-to-S90 transition from 0.69 to 0.20 wide.
  The canonical Numogram is not distinguished from a random wiring that keeps the Warp closed (C2: +0.018 [-0.084, +0.064]); that is inconclusive, not equivalence. On this evidence the transition tracks whether the furnace is closed, not the Numogram's particular wiring.
* **Q2, novelty highest in the band or rising monotonically: monotone in all three arms.** In each arm, novelty per birth is higher above the band than at the best in-band cell (all three registered tests supported with D < 0). No arm shows a band-peaked novelty.
  Per birth it is near zero in the band and rises across the whole grid to S = 3.0, with no plateau. The result holds per living agent as a secondary.

## Results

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


Seeds are shared across arms and across S, so the contrasts are paired. g was not varied.

## Deviations from the registration

1. **The registered cap-hit diagnostic could not fire.** `confirm.py` counted `population_cap` events, but the archived fission code returns before `add_agent` when the population is full, so that event is never emitted. Every cell showed a cap-hit fraction of 0, including at cap 180, where the cap plainly binds.
   The cohort was run and analysed as sealed. `cap_diagnostic.py` (written after the cohort) computes the intended quantity from the saved population series: a world is near the cap if at least 95% of the cap was living at some sampling tick, and a cell is censored at the registered 25% threshold.
   * **Cap 1,500:** at most 18 of 96 worlds were near the cap at S = 3.0 (canonical 18, closed 13, open 14) and at most 5 at S = 2.5, so no cell reaches the 25% threshold and the corrected rule censors nothing. The registered analysis is therefore unchanged. S = 3.0 novelty is mildly cap-truncated in about 13 to 19% of worlds, which lowers nu(S_top) and can only favour a peak, so the monotone result is conservative on that point.
   * **Cap 180:** under the corrected rule nearly every cell above S = 1.2 is censored (`results/cap_diagnostic_180.json`). The registered peak tests on the cap-180 data used the broken diagnostic and are **not valid**; they are not reported. Only the cap-180 S50 contrasts, which concern survival, are reported as secondaries, and the cap-180 novelty values are shown only to illustrate how a binding cap flattens novelty (0.02 to 0.04 per birth in the canonical arm at S = 1.5 to 3.0, against 0.09 to 0.37 at cap 1,500).
2. No other deviation. The replay audit and regression were run as registered.

## Audits

* Replay audit: 48 cells re-run, 0 mismatches (`results/replay_audit.txt`).
* Regression of the harness against the archived engine after the cohort: identical on seeds 1 to 3 (`results/regress_after.txt`).
* Cohort log: `results/run_cap1500.log`, `results/run_cap180.log`.

## Reading and limits

* The clean finding is topological. In this ecology the furnace's closure sets the energy a population needs to persist, and opening one Warp exit both lowers that threshold and sharpens it. This is the first result in the CyberGothic series where the closed furnace shows an unambiguous effect, in a measure the earlier closed-furnace control did not use (CLOSED-1 was inconclusive on evenness).
  It is a result about survival, not novelty. It says nothing about canonical-wiring specificity (C2 is inconclusive).
* The novelty finding is a negative one for the critical-band reading. It is also partly built in: a persisting innovation must survive 50 time units, so it is near zero where worlds barely persist, and the first-seen rule counts any new string, including a child's half-genome and a point mutant. A monotone rise with S shows that novelty in this model tracks the energy available to reproduce and survive. It does not show adaptive novelty, and it does not exclude a band effect under a different novelty measure.
* The pilot and development runs had shown this direction before the cohort ran (the registration says so). This cohort confirms it on fresh seeds and does not discover it.
* One engine, one grid, one random graph per seed, horizon 300, g fixed at native. The coefficient of variation of living size is highest at the lowest S where worlds persist and falls with S in all arms (no interior peak), but it is inflated by extinction zeros and is exploratory.
* The cohort was run by the same analyst on the same code, so the replay audit shows reproducibility and not independence.

## Not done

* g was not varied; a powered factorial in g, or an arm with a surplus-to-mutation rule (the owner's deferred exploratory arm), remain open.
* The paper has not been updated with these results.
