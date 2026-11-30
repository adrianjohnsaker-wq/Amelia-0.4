# GR3T order diagnosis (exploratory, not a registered result)

Status: exploratory. Seeds 400000 onward. Outside the registered ranges (training 91,000,000+; test 64,000,000+). Nothing here is evidence for the registered study. Its purpose is to choose the parameters of a new registration.

## Cause of the registered failure
- Each step integrates K_SUB=8 substeps of DT=0.1, so V is pulled back toward E at about 0.8 per step.
- E drifts only DRIFT=0.05 toward V per step.
- The response is argmax V, which is nearly argmax E. Noise at NOISE=0.05 does not move the argmax.
- Result, 60 runs of 24 steps, registered settings, uncued: persist 0.97, 1.18 zones per run, order gap 0.012 bits (SE 0.006).

## Effect of drift (uncued twin, 60 runs, 24 steps)
| NOISE | DRIFT | order gap (bits, SE) | persist | zones |
|---|---|---|---|---|
| 0.05 | 0.05 | 0.012 (0.006) | 0.973 | 1.18 |
| 0.05 | 0.20 | 0.063 (0.021) | 0.905 | 1.68 |
| 0.05 | 0.50 | 0.210 (0.029) | 0.753 | 3.10 |
| 0.20 | 0.50 | 0.229 (0.028) | 0.523 | 4.93 |

## Cue dependence at DRIFT 0.5, NOISE 0.05 (share of steps the cue changes the response vs the uncued twin)
- attend 0.442, complement 0.428, avoid 0.284 (S=0.42)
- S=0.25: 0.309 / 0.278 / 0.213
- S=0.60: 0.527 / 0.515 / 0.347
- Registered settings (DRIFT 0.05, S=0.42): attend 0.072, complement 0.060, avoid 0.040.

## Limits
- The cue-driven order gap at DRIFT 0.5 includes the cue sequence. The order check in a new registration must therefore use the uncued twin.
- STRENGTH was fitted at DRIFT 0.05. Its value must be refitted at the new DRIFT on training seeds before use.
- Persistence and zone counts are not reader-scored. Reader results need the registered pipeline.
