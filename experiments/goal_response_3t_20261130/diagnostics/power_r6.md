# R6 power analysis (training seeds only; blocks 6 to 21, 192 episodes)

Method: the full analysis (analyse_gr3t.analyse) on the 192 training episodes. Each contrast's standard error is (upper - lower) / (2 x 1.96) of its 95% episode-cluster interval. The pass probability at N episodes is Phi(effect / SE_N - 1.96), with SE_N = SE_192 x sqrt(192 / N). The C gate needs D, S and U to pass; the U gate needs C and W to pass. Independence is assumed across contrasts, which slightly overstates joint power if they are positively correlated.

| Contrast | Training diff (bits/step) | SE at 192 |
|---|---|---|
| D | 0.00100 | 0.00056 |
| S | 0.00190 | 0.00048 |
| U | 0.00130 | 0.00061 |
| W | 0.00070 | 0.00041 |

| N episodes | P(D) | P(S) | P(U) | P(W) | C gate | U gate |
|---|---|---|---|---|---|---|
| 384 | 0.71 | 1.00 | 0.85 | 0.68 | 0.61 | 0.41 |
| 576 | 0.87 | 1.00 | 0.96 | 0.84 | 0.84 | 0.70 |
| 768 | 0.95 | 1.00 | 0.99 | 0.93 | 0.94 | 0.87 |
| 960 | 0.98 | 1.00 | 1.00 | 0.97 | 0.98 | 0.95 |

Chosen: 768 episodes (64 blocks). Caveat: if the true contrasts are half the training estimates, power at 768 falls well below these figures. The design does not assume that.
