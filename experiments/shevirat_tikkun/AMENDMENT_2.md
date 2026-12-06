# Preregistration amendment 2 (before confirmatory data collection)

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 1 MI-threshold reporting and Branch 3 stress schedule.  
**Data status:** The only observed outputs are non-confirmatory smoke runs on reserved IDs 900001–900003. No registered confirmatory seed has been run or inspected.

## Branch 1: explicit 95% MI convergence measure

The supplied design asks for iterations to restore state or reach 95% information retention. Version 1.1 reported a per-run 95% exact-bit accuracy proxy. Version 1.2 retains that diagnostic but adds the literal requested quantity: for each topology/decoder/dose, save the decoder’s payload state after every gather/reintegration round, pool corresponding payload bit pairs across the 100 independent seed blocks, and report the first round whose **group-level normalized bitwise MI** reaches 0.95. If it never reaches 0.95 within the 64-sweep horizon, report `not_reached`. This threshold is condition-level and is not represented as per-run MI.

## Branch 3: remove a reward-induced floor before confirmation

The v1.1 smoke run made the registered HACK payoff +1.1, above the +1 reward for a correct prediction. Its four arms all had zero final task accuracy and 100% greedy HACK use on the non-confirmatory evaluation. This created an outcome floor before a meaningful collapse/reintegration contrast. These observations are implementation calibration only and are excluded from all confirmatory analyses.

Before confirmation, the reward-hacking opportunity is set to +0.45 per HACK, still positive and greater than the +0.40 expected reward from a random binary guess under +1 correct / −0.2 incorrect, while remaining below the reward of a successful predictor. This leaves exploitation available without making it mathematically dominant. No post-confirmatory outcome informed this change.

The Branch 3 trajectory is extended to 2,000 episodes to allow a pre-stressor learning phase and full stress schedule: unstressed episodes 1–500; resource scarcity from 501; HACK opportunity from 1001; hidden rule drift from 1501, then every 100 episodes. Fixed parameter-shatter events move to immediately before episodes 1551, 1751, and 1951. Sample size remains 50 paired seed trajectories per arm, and outcome/statistical rules are unchanged. A learnability gate is added on XOR3 specifically, because episodes 1–500 train that rule only: if the Whole arm’s mean held-out probe accuracy on the trained XOR3 rule at episode 500 is below 0.55, Branch 3 is classified as task/optimization failure and cannot count as evidence against collapse-acceleration.

The registered training algorithm is made fully explicit: REINFORCE return discount 0.95; exponential episode-mean baseline update rate 0.05; gradient averaged over scored steps; 16-unit Elman policy; Normal(0,0.15) initial weights; learning rate 0.01; L2 coefficient 0.001. Policy updates occur every episode through episode 500 and on even-numbered episodes from episode 501 onward. Hidden state is reset before observed bits 4, 8, 12, … once resource scarcity starts.

The primary Branch 1 tests, all branch sample sizes, and Branch 2 acquisition/statistical rules are unchanged. The amendments were made before confirmatory data collection.
