AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# AQ–Numogram / DigitWorld r7 development report

**Classification:** development calibration only; one engineered source family; not a full AIM test.

## Dose sweep

| Requested resource depletion | Mean TV distance | 95% block-bootstrap interval |
|---:|---:|---:|
| 0.0 | 0.1489 | [0.1284, 0.1673] |
| 0.5 | 0.1489 | [0.1294, 0.1677] |
| 1.0 | 0.1489 | [0.1294, 0.1680] |
| 2.0 | 0.1489 | [0.1292, 0.1672] |
| 4.0 | 0.1489 | [0.1298, 0.1672] |

## Matched recovery arms

| Arm | Final TV distance | Recovery amount | Forecast hit rate |
|---|---:|---:|---:|
| canonical | 0.3334 | -0.1845 | 0.0208 |
| random_aq | 0.3319 | -0.1830 | 0.0208 |
| direct | 0.3334 | -0.1845 | 0.0417 |
| rewired | 0.2933 | -0.1444 | 0.0312 |
| yoked | 0.3326 | -0.1838 | 0.0208 |
| shuffled | 0.2840 | -0.1351 | 0.0104 |
| sham | 0.2965 | -0.1476 | 0.0104 |
| no_shock | 0.3334 | -0.1845 | 0.0208 |

## Scope

The source is the repository's virtual DigitWorld ecology. The result can describe intervention effects in this engine. It cannot establish physical-world malleability, biological agency, the Tree of Life mapping, retrocausality, or the full behavioural AIM.
The seed block is the unit of inference; repeated intervention rounds are nested. All intervals are descriptive bootstrap intervals for development, not confirmatory tests.
