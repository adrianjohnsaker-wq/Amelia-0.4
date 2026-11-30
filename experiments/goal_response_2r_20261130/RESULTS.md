# GOAL-RESPONSE-2R: results (30 November 2026)

**What was produced.** The replication of GOAL-RESPONSE-2, sealed first (RFC 3161, 30 November 09:35:57 UTC, 102 files, receipt PASS) and run once on Actions in the same pinned environment as GOAL-RESPONSE-2 (Python 3.8.18, torch 1.8.1+cpu): six blocks of twelve episodes of 24 steps (blocks 6, 7, 12, 13, 14, 15; three of each stance), each with eight arms (live, circle, uncued, yoked, delayed, shuffled, content-scrambled, no signal) and twenty-four mirror and noise episodes: 72 registered episodes. The same seeds again under the secondary re-seating rule, and a switch block (block 16) of 12 episodes reported apart. The code, the constants and the 0.4 source are those sealed in GOAL-RESPONSE-2: the verify job checked this study's 102 files and all 60 files of GOAL-RESPONSE-2's own bundle. Every block's commitments were verified and every lock came before its reveal; the self-test passed. The relay is not part of this study.

**The code, read by the registered rule: I5, replicated.** S0 passed (the structure-only reader's loss on the live stream is 2.525 bits a step below its loss on the same stream shuffled in time, [-2.740, -2.312]). Z passed (the mirror's information +0.209 bits, above every shift; noise's +0.008, not above). C passed: the live two-way gain (what reading the stance adds to the interface's own structure, bits a step) exceeds the delayed, shuffled and uncued partner, and U passed: it exceeds the content-scrambled partner, every interval's lower end above zero.

| Live two-way gain minus | GOAL-RESPONSE-2 (48 episodes) | Replication (72) | Pooled description (120) |
|---|---|---|---|
| delayed | +0.030 [+0.013, +0.047] | +0.032 [+0.017, +0.049] | +0.031 [+0.020, +0.044] |
| shuffled | +0.034 [+0.017, +0.053] | +0.023 [+0.009, +0.040] | +0.028 [+0.016, +0.040] |
| uncued | +0.031 [+0.016, +0.048] | +0.033 [+0.018, +0.051] | +0.032 [+0.021, +0.045] |
| content-scrambled | +0.030 [+0.013, +0.049] | +0.027 [+0.013, +0.043] | +0.028 [+0.017, +0.041] |
| yoked | +0.037 [+0.019, +0.055] | +0.040 [+0.025, +0.056] | +0.038 [+0.027, +0.051] |
| no signal | +0.055 [+0.034, +0.076] | +0.044 [+0.028, +0.062] | +0.048 [+0.035, +0.062] |

The replication's contrasts are the size of the registered run's (+0.02 to +0.04 bits a step, about 0.03), not the rehearsal's (+0.015, read I0); the registration said that if GOAL-RESPONSE-2's contrasts were right I5 was the likely reading, and it was. The margin stays thin: the lower ends are +0.009 to +0.018 bits a step, so the code is a statement about a small increment that now holds on two samples (120 episodes in all). The re-seating arm reads I5 again (delayed +0.043 [+0.028, +0.059], shuffled +0.030 [+0.017, +0.045], uncued +0.032 [+0.019, +0.046], content-scrambled +0.034 [+0.021, +0.047]).

**The pooled description (120 episodes) printed V, and that is a chance event in the gate, not in the contrasts.** In the pooled set the noise control's pooled information (+0.015 bits over 2,760 pairs) exceeded all 20 circular shifts, which under no effect happens about once in 21 times; the replication's own Z (noise +0.008 over 1,656 pairs) and GOAL-RESPONSE-2's (noise +0.007) did not. The pooled analysis is descriptive and its code is not the replication's code; it is reported as printed.

## What the interface predicts (as in GOAL-RESPONSE-2)

Bits a step over steps 2 to 24 (uniform 3.322; GOAL-RESPONSE-2 in brackets): habit 2.654 [2.677]; **field reader 1.932 [1.988]**; structure-only 1.958 [2.019]; path-only 2.737 [2.917]; symbols reader 1.188 [1.216]; the partner's own virtual 1.126 [1.152].

- The field reader predicts the partner's next zone **0.722 bits a step better than habit** [-0.819, -0.627] ([-0.811, -0.567] in GOAL-RESPONSE-2). Of that, **0.696 is the interface's own gates** (structure only against habit [-0.795, -0.596]) and **0.026 is reading the stance** (field against structure only, -0.026 [-0.041, -0.013]; -0.031 before): the partner is a Numogram, a Numogram predicts a Numogram from its own structure, and the stance adds about 4% on top.
- **The virtual carries it and the actual does not**: the path-only reader is 0.805 bits worse than the field reader [+0.683, +0.929], and reads the stance at chance (0.236).
- **What the interface's gates lose**: reading the same partner through the field costs 0.744 bits a step against reading its zones directly [+0.649, +0.842] (0.772 before): the partner's zone is an exit of the interface's in 47% of steps.
- **Every control does worse than the live partner on the live partner's zones** (all seen): yoked +2.471 bits a step worse, no signal +2.220, shuffled +1.174, delayed +1.091, content-scrambled +0.836, uncued +0.632, circle +0.519. The live two-way gain is +0.026 and that of each recorded, uncued or silent control between -0.018 and +0.003.
- **The circle control**: the circle arm (the interface rebuilt at every step) is predicted 0.272 bits better than the live arm [+0.144, +0.396], a difference the study can see (+0.129 [-0.014, +0.259] before, not seen): the interface's carry-over does not help it read this partner and, in this sample, makes the partner harder to read. The circle also changes the interface's path, so this is not the value of habit by itself.

## The stance, read blind

Chance 0.25; 72 episodes: field reader **0.528** (38 of 72) [0.604], path reader 0.236, symbols reader 0.611 (44 of 72) [0.667]. Against yoked 0.222: +0.306 [+0.167, +0.444]; against no signal 0.306: +0.222 [+0.083, +0.361]; against chance: +0.278 [+0.167, +0.389]; all seen. The symbols reader's lead over the field reader, +0.083 [-0.028, +0.194], is not (it could have seen one of at least 0.111). By stance the field reader gets *attend* 13 of 18, *avoid* 13 of 18, *complement* 8 of 18 and *indifferent* 4 of 18, reading *indifferent* as *attend* 11 times: the same weakness as before (4 of 12 earlier).

The model-free information measure (pooled, 20 circular shifts): the live arm +0.0157 bits, above every shift this time (-0.0008 and not above before); by stance *avoid* +0.102 and *complement* +0.062 above every shift, *attend* +0.048 and *indifferent* -0.014 not; the mirror +0.209 above, noise +0.008 not.

## The spiral, the Warp, the switch

- **The spiral.** The interface's row at a revisited zone had moved in 79% of revisits (mean L1 0.012; by stance 0.010 to 0.013); zero for the circle control by construction.
- **The Warp.** The interface entered the Warp {3, 6} in 58 of 72 episodes (first passage at step 8.3) and the partner in 55 (8.0).
- **The switch block** (block 16, an unannounced stance change at a hidden step, hazard 0.08), reported apart: the reader's leading stance had become the final stance and stayed so in 6 of 12 episodes (mean latency 8.7 steps), and in 6 never; the loss over the four steps after the switch was 1.976 bits against 1.657 before (2.182 against 1.978 earlier).
- **The re-seating arm**: field reader 2.181 bits a step against habit 3.099 (-0.918 [-0.977, -0.855]), the stance increment -0.026 [-0.039, -0.014], stance accuracy 0.597 (symbols 0.653; yoked 0.264, no signal 0.236). The absorbing rule is not what makes the result.

## Limits

The partner is a Numogram of the interface's own kind and its stance is a policy over a cue we wrote; the finding that the interface predicts it mostly by its own structure is what a sibling-kind other would be expected to show, and the stance increment (about 0.03 bits a step) is the part that is not structure. A replication on the same code and kind of partner says that the increment holds across seeds, not that the design measures what it is meant to. The pooled description includes data already seen. Seventy-two episodes can still miss a contrast of 0.015. Nothing here says anything about the Outside, about a mind, or about the three syntheses beyond what the measures show.
