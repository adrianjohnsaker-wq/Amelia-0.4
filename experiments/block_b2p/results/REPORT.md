# B2 prime result

- verdict: **NOT_VALIDITY_SPECIFIC** (alpha 0.00714)
- lineages: 192

## Primary: gate-valid ordering minus same-multiset scramble, memory state after passage

- multivariate sign-flip p 1.99996e-05; primary criterion met: True
  - strain_mass: mean +0.00458, d_z +0.65, p 2e-05, Holm p 8e-05
  - hysteresis: mean +0.00732, d_z +0.49, p 2e-05, Holm p 8e-05
  - bias_mag: mean +0.00002, d_z +0.59, p 2e-05, Holm p 8e-05
  - strain_hhi: mean +0.00008, d_z +0.21, p 0.003, Holm p 0.003

## Negative control: scramble set A minus scramble set B

- multivariate p 4e-05; control satisfied (p > 0.05): False
  - strain_mass: mean -0.00077, d_z -0.32, p 2e-05
  - hysteresis: mean -0.00070, d_z -0.23, p 0.0016
  - bias_mag: mean -0.00000, d_z -0.20, p 0.00572
  - strain_hhi: mean +0.00000, d_z +0.00, p 0.9666

## Dose-response across 84 forms, centred within zone-multiset family (descriptive)

- strain_mass: mean Spearman rho +0.086, p 2e-05
- hysteresis: mean Spearman rho +0.084, p 2e-05
- bias_mag: mean Spearman rho +0.049, p 2e-05
- strain_hhi: mean Spearman rho -0.027, p 0.0001

## Behavioural late release, valid minus scrambled (descriptive)

- multivariate p 5e-05
  - zone_entropy: mean -0.00011, Holm p 1
  - transition_entropy: mean -0.00021, Holm p 1
  - distinct_zones: mean +0.00000, Holm p 1
  - distinct_4grams: mean -0.00152, Holm p 1
  - non_echo_breadth: mean -0.00152, Holm p 1
  - warp_occupancy: mean +0.00004, Holm p 1
  - bias_mag: mean +0.00003, Holm p 0.0005
  - activation_hhi: mean -0.00001, Holm p 0.0005
  - hysteresis: mean +0.00001, Holm p 1
  - strain_mass: mean +0.00476, Holm p 0.0005
