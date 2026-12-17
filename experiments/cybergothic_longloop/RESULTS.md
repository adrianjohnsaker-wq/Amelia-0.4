# LOOP-1 results

Sealed at `755dca0f` (registration and SHA-256 of every frozen file); cohort run afterwards on the registered 96 seeds (188000001 to 188000096): 2 arms x 12 S0 x 6 cells x 96 seeds = 13,824 worlds, no deviation.
Raw results `results/loop1_cohort.json.xz` (SHA-256 `5d3e3f52f505a5a3addab43bea9106625bc614de1381e34c79c99c55472b81a3`), analysis `results/analysis.json`.
**Gate:** `GATE PASS` before and after. **Replay audit:** 48 rows re-run, 0 mismatches. **Guards:** all 12 claims evaluable; no S50 censored by the grid; largest near-cap fraction 0.010, so no cell is cap-censored.
All results are about the **extended** model (surplus paid into zone capture).

## Registered claims (Holm step-down at 0.05 over 12; 20,000 seed-cluster resamples)

S50 is the starting capture S0 at which half the worlds persist (isotonic fit over 12 values).

| S50 (95% by claim) | Native | Expenditure only | Loop LAM 0.01 | Replay 0.01 | Loop LAM 0.1 | Replay 0.1 |
|---|---|---|---|---|---|---|
| Numogram (Warp closed) | 1.19 | 1.29 | 1.06 | 1.03 | 0.59 | 0.61 |
| One Warp exit | 0.91 | 0.99 | 0.92 | 0.91 | 0.50 | 0.50 |

| Claim | Contrast | Estimate [95%] | p (Holm threshold) | Result |
|---|---|---|---|---|
| X_canonical | S50 expenditure-only minus native | +0.108 [0.032, 0.175] | 0.0069 (0.0083) | supported |
| X_open | same | +0.078 [0.056, 0.106] | 0.0001 (0.0045) | supported |
| L_canonical_0.01 | S50 native minus loop | +0.126 [0.037, 0.240] | 0.0044 (0.0071) | supported |
| L_canonical_0.1 | same | +0.600 [0.517, 0.704] | 0.0001 (0.0042) | supported |
| L_open_0.01 | same | −0.005 [−0.031, 0.022] | 0.7136 (0.0250) | inconclusive |
| L_open_0.1 | same | +0.412 [0.382, 0.440] | 0.0001 (0.0050) | supported |
| F_canonical_0.01 | S50 replay minus loop | −0.027 [−0.107, 0.006] | 0.3032 (0.0125) | inconclusive |
| F_canonical_0.1 | same | +0.024 [−0.040, 0.110] | 0.4956 (0.0167) | inconclusive |
| F_open_0.01 | same | −0.010 [−0.023, 0.003] | 0.2018 (0.0100) | inconclusive |
| F_open_0.1 | same | −0.003 [−0.015, 0.010] | 0.7318 (0.0500) | inconclusive |
| W_uniform | canonical Warp share of capture minus 0.2 (loop, LAM 0.1) | +0.343 [0.330, 0.355] | 0.0001 (0.0056) | supported |
| W_closed_open | canonical minus open Warp share | +0.338 [0.325, 0.351] | 0.0001 (0.0063) | supported |

## Reading

* **Spending surplus without reinvesting it costs persistence (X).** It raised S50 by about 0.1 in both arms.
* **Reinvestment lowers the supply needed (L), except weakly with an open exit.** The strong loop cut S50 from 1.19 to 0.59 (Warp closed) and from 0.91 to 0.50 (one exit). The weak loop helped only with the Warp closed (1.19 to 1.06); with an exit open its S50 did not differ measurably from native.
* **The feedback form is not shown to matter (F).** In all four contrasts the loop was not distinguished from the same capture schedule applied from outside at the same cost (point estimates between −0.03 and +0.02). Inconclusive is not equivalence, but the intervals are narrow (at most 0.15 wide, and 0.03 for the open arm), and survival curves for loop and replay overlap at every S0.
  So on this rule the loop works through the level of capture it builds.
* **The loop builds the furnace where the Warp is closed (W).** With the Warp closed the two Warp zones held on average 0.54 of the capture in the persisting loop worlds (0.343 above the uniform 0.2), against 0.20 with one exit. (Descriptive: the Warp share fell with starting capture, from 0.69 at S0 = 0.5 to 0.25 at 1.6.)

## Descriptive (not registered)

* Survival at the strong loop is graded at low S0 and does not collapse sharply: Numogram 0.07, 0.26, 0.44, 0.51, 0.61, 0.75 at S0 = 0.3 to 0.8, against 0.00 for native; the open arm goes 0.03, 0.15, 0.50, 0.90.
* **Heat:** meltdown share of deaths in the strong-loop Numogram worlds was 0.68 at S0 = 0.8 (native 0.10), 0.67 at 1.2 (0.31) and 0.60 at 1.6 (0.48); with one exit 0.23 to 0.25 (native 0.03, 0.22, 0.29). Capacity arrives with heat when the Warp is closed.

## Limits that bear on these results

One rule among many (saturating capture, no decay, zone-level capture, one cost fraction, constants chosen on development seeds). The replay matches the loop's capture on average and not event by event. S0 is the starting capture; the loop's effective supply is higher.
The F claims are inconclusive and not equivalences. Same analyst and code; replay is reproducibility, not independence. This is not a test of Land's text or of any real recursion.
