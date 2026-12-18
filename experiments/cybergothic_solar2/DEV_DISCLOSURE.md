# SOLAR-2 development disclosure

Everything below is development data (seeds 191099901–912, 12 per cell; not the confirmatory seeds 194000001+). Harness: the version in this directory.

Pilot: 5 arms × S ∈ {0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.5, 3.0, 4.0, 5.0} × 12 seeds = 660 worlds. File `dev/dev_191099901.json.xz`.

Survival (of 12): S = 0.8 → 0 in every arm; S = 1.0 → canonical 4, closed 6, open 7, placebo_outside 3, placebo_entrance 2; S = 1.2 → 11, 8, 11, 10, 11; S ≥ 1.4 → 11–12 everywhere. The population cap (1,500) was never reached.

Burden at S = 2.0 and 3.0 (means per world):

| arm | meltdowns | flights | catastrophes |
|---|---|---|---|
| canonical | 188 | 629 | 1,521 |
| closed | 215 | 670 | 1,653 |
| open | 92 | 20 | 1,223 |
| placebo_outside | 192 | 710 | 1,639 |
| placebo_entrance | 237 | 754 | 1,659 |

Smoke run of `analyse2.py` on this file (5-point S grid, 2,000 resamples, so for plumbing only): SC1 +0.03, SC2 +0.06 (both n.s.); SC3 −123 meltdowns, SC4 −650 flights, SC5 placebo − open +100 / +145.

Consequence for the design: S50 differences are small on this ecology and are kept as SC1/SC2 without a directional expectation. The heat-death and line-of-flight contrasts are the claims that carry the experiment. No design choice was changed after seeing the pilot except the S grid (0.8–1.6 plus 2.0, 3.0) and the burden plateau (2.0, 3.0).
