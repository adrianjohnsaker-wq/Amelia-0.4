# R7 power analysis (training seeds only; blocks 6 to 41, 432 episodes)

Method as in power_r6.md: the full analysis on the training episodes; SE of each contrast from its 95% interval; pass probability Phi(effect / SE_N - 1.96) with SE_N = SE_384 x sqrt(384 / N); the C gate needs D, S and U; the U gate needs C and W; independence assumed.

Training estimates at 432 episodes (bits per step; SE at 384 episodes as computed by the analysis):
- D 0.00030 (SE 0.00033); S 0.00110 (SE 0.00033); U 0.00060 (SE 0.00041); W 0.00050 (SE 0.00026)
- These are smaller than the 192-episode estimates (D was 0.0010). The earlier estimates were noisy and high.

Pass probability by N (C gate / U gate): 768 episodes 0.14 / 0.11; 1,152 0.25 / 0.23; 1,536 0.37 / 0.36.

Required for 80% power on both gates (D binds): 3,712 episodes (309 blocks).

Note: the R6 test estimate for D (0.0008) is above this training estimate. The R7 design does not assume the R6 value.
