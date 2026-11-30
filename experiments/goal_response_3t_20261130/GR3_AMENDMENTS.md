# GOAL-RESPONSE-3: amendments to design v1 found in development (30 November 2026). Nothing registered, sealed or run.

## A1. V2 (exact intervention) redefined
Summed absolute voltage change cannot distinguish stances. The tissue's dynamics are linear in the injected
current and the ring Laplacian conserves total voltage, so the summed change is the same for every driven cell
(0.3417 for attend, complement and avoid alike). V2 is now the share of steps in which the cue changes the
response (the most depolarised cell), on the same state and noise, per stance.
Development values (noise 0.35, strength 0.6, 200 episodes): attend 0.106, complement 0.111, avoid 0.063.

## A2. V3 (goal-bearing) redefined: paired, noise-matched
The v1 surrogate (a different network) measured network variation, not stance (null 0.90). The null is now the
same stance under two noise draws, with network and cue sequence fixed per seed. Paired by episode, 2,000
bootstrap resamples, goal-bearing if the interval for (stance divergence minus noise-only divergence) lies above zero.

## A3. The tissue's noise is a declared parameter, and v1's value fails V3
| noise (per substep) | strength | stance divergence | noise-only | paired difference [95% CI] | goal-bearing |
|---|---|---|---|---|---|
| 0.35 (v1) | 0.6 | 0.191 | 0.397 | -0.206 [-0.231, -0.182] | no |
| 0.05 | 0.6 | 0.205 | 0.068 | +0.138 [+0.112, +0.165] | yes |
| 0.05 | 0.3 | 0.105 | 0.073 | +0.032 [+0.018, +0.047] | yes |

At noise 0.35 the tissue's response is dominated by noise: a cue changes it in 6 to 11 percent of steps, while
the same stance under a different noise draw diverges more often than two stances do. v1 as written would void.
Caveat, which must be stated in any registration: noise 0.05 was chosen after seeing V3 at 0.35. That is tuning on
a verification statistic. It is acceptable only if the registered run uses seeds never used in development, and
if the noise is declared as an amendment to v1 with these numbers.

## A4. Strength matched to GR2's partner at noise 0.05
Calibration (the GR2 measure: information the cue adds to the next response beyond the last, bits a step, minus
circular-shift surrogates; 120 episodes):
| strength | attend | complement | avoid | mean | GR2 partner (κ_B 1.0): attend / complement / avoid, mean |
|---|---|---|---|---|---|
| 0.3 | 0.058 | 0.067 | 0.051 | 0.059 | 0.043 / 0.038 / 0.122, mean 0.067 |
| 0.6 | 0.163 | 0.161 | 0.102 | 0.142 | (above the matched range) |
The matched strength lies near 0.3 to 0.35. The stance profile still differs: the tissue responds more to attend
and complement, and the Numogram partner responded most to avoid. That difference is reported as a difference
of kind, not corrected away.

## Decisions for you
1. Noise: keep v1's 0.35 (V3 would void; the study would report the tissue as not goal-bearing at the response level, a
   legitimate null) or register 0.05 as a declared amendment, fitted on fresh seeds. *Recommendation: run both as
   registered arms, with 0.05 as the primary and 0.35 as the secondary.*
2. Strength: fit exactly to 0.067 mean at the chosen noise on fresh training seeds.
3. Language layer: still blocked by the provider key (401 on the repository secret, 11:25 UTC run).
