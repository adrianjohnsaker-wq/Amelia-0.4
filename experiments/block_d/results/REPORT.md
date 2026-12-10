# Block D result (computational part)

## D1 convention formation

- verdict: **FAIL**
- sessions 192; chance 0.25; mean first-attempt success by epoch:
  - canonical: 0.290, 0.311, 0.242, 0.212, 0.285, 0.210, 0.266, 0.277
  - memoryless: 0.346, 0.213, 0.270, 0.274, 0.278, 0.259, 0.266, 0.289
  - rewired: 0.270, 0.254, 0.284, 0.296, 0.292, 0.313, 0.326, 0.321
- rise_across_epochs: mean -0.0285, d_z -0.232, p 0.99928, criteria met: False
- canonical_over_memoryless: mean -0.0055, d_z -0.043, p 0.732845, criteria met: False
- canonical_over_rewired: mean -0.0519, d_z -0.360, p 1, criteria met: False

## D4 closed against yoked

- verdict: **FAIL**
- final-third success: closed 0.272, yoked replay 0.316, shuffled-order replay 0.323
- closed minus yoked: mean -0.0444, d_z -0.331, p 1

## D2 re-encounter

- verdict: **FAIL**
- donors 96; chance 0.0104
- delay 0: pattern 0.229 (perm p 0.0004998), matched non-pattern 0.167, paired p 0.1712
- delay 15: pattern 0.073 (perm p 0.0004998), matched non-pattern 0.042, paired p 0.2513
- delay 30: pattern 0.021 (perm p 0.2614), matched non-pattern 0.031, paired p 0.8153
- delay 60 (analysed separately): pattern 0.042 (perm p 0.01899), matched non-pattern 0.042, paired p 0.6578
- delay 90: pattern 0.042 (perm p 0.02499), matched non-pattern 0.042, paired p 0.6362
- pooled excess over control excluding delay 60: mean 0.0208, d_z 0.096, p 0.2057

No result is repaired by a second run on different seeds.
