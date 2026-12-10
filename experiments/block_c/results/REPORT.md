# Block C result

## C1 individuation

- verdict: **PASS**
- re-identification across probe change 0.062; at state noise 0.2 0.042; chance 0.0052
- rates by noise level [0.0, 0.05, 0.1, 0.2, 0.4, 0.8]: 0.062, 0.078, 0.068, 0.042, 0.042, 0.010
- rates by steps of continued life [1, 2, 4, 8, 16, 32, 64, 128]: 0.068, 0.057, 0.047, 0.042, 0.052, 0.052, 0.047, 0.021
- persistence half-life (steps): 128

- against 24 degree-preserving rewires, rate_sigma_0.2: canonical 0.042, rewire mean 0.047, max 0.094, rank p 0.720
- against 24 degree-preserving rewires, rate_drift_16: canonical 0.062, rewire mean 0.056, max 0.094, rank p 0.440

## C2 equifinality

- verdict: **FAIL**
- lesioned lineages 154 of 192; route changed in 1.000; identity recovered 0.000 (chance 0.006; permutation p 1; unlesioned cross-probe baseline 0.071); recovered by a changed route 0.000
- paths re-merge in 0.916; mean detour 34.4 steps
- against 24 rewires on 96 lineages: canonical 0.000, rewire mean 0.014, max 0.031, rank p 1.000

## C3 transplant and ablation

- verdict: **PASS**
- mean distance to donor orbit: BOTH_ABL 3.536, FULL 2.754, MAG_ABL 3.515, NEUTRAL 3.536, SCRAMBLED 4.587, TRANS_ABL 2.852, ZERO0_DONOR 4.856
- FULL closer than SCRAMBLED: mean 1.833, d_z 0.790, p 1.99996e-05
- ablation (BOTH_ABL) farther than FULL: mean 0.782, d_z 0.822, p 1.99996e-05
- MAG_ABL_minus_FULL: mean 0.761, d_z 0.812, p 2e-05 (descriptive)
- NEUTRAL_minus_FULL: mean 0.782, d_z 0.822, p 2e-05 (descriptive)
- NEUTRAL_minus_SCRAMBLED: mean -1.051, d_z -0.401, p 1 (descriptive)
- TRANS_ABL_minus_FULL: mean 0.098, d_z 0.082, p 0.132 (descriptive)
- ZERO0_DONOR_minus_FULL: mean 2.102, d_z 0.653, p 2e-05 (descriptive)

## C4 anticipation

- verdict: **PASS**
- mean standardised error: M 0.767, P 0.354, S 0.525
- gain over state-only baseline 0.1706 (95% interval lower bound 0.0530); over Markov surrogate 0.4125 (lower bound 0.1473)

No result is repaired by a second run on different seeds.
