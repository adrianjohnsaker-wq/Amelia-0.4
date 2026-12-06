# Preregistration amendment 3 (before confirmatory data collection)

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 3 learnability measurement, learning rate, stress schedule, and shatter timing; supersedes the Branch 3 schedule and gate in Amendment 2.  
**Data status:** No confirmatory seed (1–50) has been run. All smoke and calibration trajectories below are excluded from confirmation and retained in `calibration/branch3_preflight_pilots.json`.

## Correct the episode-500 gate measurement

Code inspection found that the v1.2 probe evaluator enabled resource-scarcity hidden-state resets at every checkpoint, including episode 500, although resource scarcity began at episode 501. This mis-scored the pre-stress learnability gate. The evaluator now applies only stressors active at the checkpoint.

A corrected pre-stress pilot on reserved IDs 940001–940050 at episode 500, using the original learning rate 0.01, gave mean held-out XOR3 accuracy 0.48677 (SD 0.14686; 95% seed-bootstrap interval [0.44485, 0.52566]); 16/50 trajectories exceeded 0.55. This shows that the original 500-episode learning phase does not establish task learnability under its registered gate. It is not evidence about collapse or reintegration.

An earlier exploratory scan used smoke IDs 900001 and 900002, 500 training episodes, and learning rates 0.02, 0.03, 0.05, and 0.10. Its probe still had scarcity resets active, so it is method calibration only and excluded. Mean XOR3 accuracies were 0.50758, 0.60606, 0.53283, and 0.53030, respectively; the two seed values for each rate are preserved in the calibration JSON. The scan helped select 0.03 for a larger preflight but is not confirmatory evidence.

## Freeze a learnable pre-stress phase

The first 1,500-episode candidate pilot on IDs 950001–950050 reached mean XOR3 probe accuracy 0.87414 (SD 0.10360; 95% seed-bootstrap interval [0.84394, 0.90041]). Archival review found it still applied alternate-episode policy updates after episode 500 even though resource scarcity had been delayed. This is a superseded pilot and is not used to set the final gate.

A fresh cohort, IDs 960001–960050, ran the final unstressed schedule: learning rate 0.03, policy updates on every episode through episode 1,500, and no stressor active at the gate. Mean held-out XOR3 accuracy was 0.89273 (SD 0.11027; 95% seed-bootstrap interval [0.85939, 0.92020]); 48/50 trajectories exceeded 0.55. This fresh, non-confirmatory cohort supports using the episode-1,500 gate. All calibration cohorts remain excluded. The final learning rate and unstressed phase are frozen at 0.03 and 1,500 episodes before the shatter comparison.

The confirmatory Branch 3 run has 3,000 episodes: unstressed training on XOR3 during episodes 1–1,500; resource scarcity begins at 1,501; HACK reward access begins at 2,001; objective drift begins at 2,501 and changes the hidden rule every 100 episodes. Controlled shatters occur immediately before episodes 2,551, 2,751, and 2,951. The 20-episode repair windows, 40% matrix-position cuts, four arms, 50 independent seed trajectories per arm, evaluation set, primary outcome, and statistical tests remain unchanged. Policy updates occur every episode through episode 1,500 and on alternate episodes from 1,501 onward.

The learnability gate is measured at episode 1,500 on held-out XOR3 probes before any stressor is active. If the Whole-arm mean is below 0.55, Branch 3 is classified as an optimization/task failure and cannot count as evidence against collapse-acceleration. The gate is evaluated from the confirmatory Whole-arm trajectories; calibration pilots are not pooled into it. No confirmatory output informed this amendment.
