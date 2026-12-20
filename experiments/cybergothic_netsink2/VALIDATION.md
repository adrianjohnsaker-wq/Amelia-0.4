# Validation of the rebuilt ledger against the reduced LIFETIME-6 data

Against `../cybergothic_netsink/wiring_reduced.json` (canonical_closed graph: net sink about 263 to 283 per 1,000 agent-time, fission births 106 to 124, living at the horizon about 9 to 17, mean positive energy about 3.2 to 3.7).

| quantity | reduced data (canonical closed) | rebuilt ledger | verdict |
|---|---|---|---|
| world scale: fission births, living at 360 units | about 106 to 124, 9 to 17 | 136 to 139, 26 to 28 | same order; the rebuilt world is somewhat larger |
| net sink per 1,000 *agent-time* (living-agent integral) | about 265 | about 99 | **does not match** |
| net sink per 1,000 *agent actions* | about 265 to 283 | about 322 | order matches, 15 to 20% high; the reduced data's "agent-time" is probably an action-count denominator, an inference |
| correlation of net sink with fission births across worlds | −0.86 | −0.74 to −0.77 (per action); +0.40 to +0.69 (per agent-time) | **sign and size reproduce only for the per-action reading** |
| correlation with mean positive energy | +0.72 | +0.36 to +0.39 | sign reproduces, weaker |
| correlation with living at the horizon | −0.57 | −0.67 | reproduces |
| effect of schedule P2 against the steadier schedules on fission births | −12.9 | +1.8 [−1.8, +5.4] | **does not reproduce** |
| P2 minus mean(P48, STABLE) in net sink | +1.8 [−14.0, +16.8] | +0.03 [−1.5, +1.6] (per action) | both consistent with a small contrast; the rebuilt schedules barely differ |

## What this licenses

* The rebuilt ledger is **not** a reproduction of the sealed module and its schedule is not the original: the schedule effect on population (fission births) did not reproduce, and in the rebuilt world all four schedules are nearly indistinguishable. A decomposition of *the* R1 contrast by ledger entry therefore cannot be done here.
* What it can do is describe the **structure of the accounting** under the per-action reading: metabolism is a fixed 0.24 per action, so it is **74.6%** of the level of net sink per 1,000 actions and contributes **no variance** by construction; the variation across worlds is carried by salvage (37% of the variance), shrapnel (22%), decoy (13%), heat (11%) and ampy feedback (11%), which together are about a quarter of the level. If the sealed module also normalised by actions, the paper's net sink rate is mostly a constant, and the P2 contrast could only live in those smaller entries. If it normalised by something else, this says nothing.
* The paper describes the reserve as positive energy "per living agent-tick"; if a tick is one agent action, that supports the per-action reading, but the module that defined it is not available and the reading remains an inference.
* Whether the original agent-time was actions is an inference from the covariate signs and the level; it could not be checked against the source.
