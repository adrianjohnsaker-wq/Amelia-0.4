# Preregistration amendment 4 (before confirmatory data collection)

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 3 trajectory independence and uncertainty estimation.  
**Data status:** No confirmatory trajectory (Whole IDs 1–50, local-spark IDs 51–100, random-spark IDs 101–150, global-reintegration IDs 151–200) has been run. All previous smoke runs used shared arm seed IDs and are non-confirmatory.

A final inference audit found that the v1.3 implementation reused seed IDs, initial weights, task sequences, and evaluation sets across Branch 3 arms, while the registered primary test was the independent-samples Mann–Whitney U. That combination does not match the supplied design’s independent trajectories per condition. Before confirmation, the four arms now receive disjoint seed-ID ranges, which also gives them independent initializations, training streams, probes, and evaluation sequences. The primary and secondary Mann–Whitney tests therefore compare independent samples as specified. Bootstrap confidence intervals resample trajectories independently within each arm; they are no longer paired by seed. The full sample remains 50 trajectories per arm, and all outcomes, stressors, repair rules, and decision thresholds are unchanged.

Earlier shared-seed smoke outputs remain archived only as code-path calibration and are excluded from every confirmatory analysis. The Branch 3 calibration pilot used Whole-arm trajectories only and is unaffected by this arm-independence correction.
