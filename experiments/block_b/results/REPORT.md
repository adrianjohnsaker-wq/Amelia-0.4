# Block B result

## B1 passage-length dose-response

- verdict: **LEAKY_INTEGRATION**
- responsive at 32 events: True (p 1.99996e-05); Warp-specific against matched non-Warp passage at 32 events: True (p 1.99996e-05)
- effect magnitude by passage length [1, 2, 3, 5, 8, 13, 21, 32]: 0.199, 0.390, 0.561, 0.852, 1.161, 1.733, 2.520, 3.335
- matched non-Warp passage: 0.280, 0.430, 0.594, 0.791, 1.008, 1.253, 1.796, 2.131
- entry share (one event over 32 events): 0.060
- bootstrap best-model fractions {'exp': 1.0, 'hill': 0.0, 'lin': 0.0}; Hill clear-margin fraction 0.000
- full-data Hill fit: h 1.5, K 14.38; exponential tau 28.12

## B2 form specificity

- verdict: **FAIL**
- decoding accuracy, intact gate-walk forms 0.225, order-scrambled twins 0.302 (chance 0.167)
- intact against permutation null p 0.00019996; order effect (intact minus scrambled) p 1, d_z -0.344

## B3i terminality contrast

- verdict: **PASS**
- multivariate p 1.99996e-05; surviving components ['bias_mag', 'activation_hhi', 'strain_mass']; with d_z >= 0.25: ['bias_mag', 'activation_hhi', 'strain_mass']
- fraction of open-topology passages that left the Warp pair: 0.979

## B3ii canonical against degree-preserving rewires (secondary, descriptive)

- canonical trace magnitude 0.9208; rewires valid 99; rewires at or above canonical 69; rank p 0.7000
- rewire magnitude range 0.7260 to 1.3233, mean 0.9763

No result is repaired by a second run on different seeds.
