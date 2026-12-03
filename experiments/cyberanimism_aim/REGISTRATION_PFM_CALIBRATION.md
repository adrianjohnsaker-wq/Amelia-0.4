# Cyberanimism PFM calibration v3

**Status:** Development calibration only. Not registered as a confirmatory study. No claim about consciousness or the Outside.

AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

## Purpose and source

This stage checks whether the measurement pipeline can separate three behaviors in a known, hand-engineered stateful source. It uses the repository's ProcessFieldMemory.py module, whose declared persistence scope is one Python process session. These sessions are calibration data; they do not count as independent source-family replication.

## Session and intervention design

- 32 fresh source sessions, each in new Python worker processes.
- Eight interaction-history classes. Each history contains eight transitions, including two repetitions of one class-specific transition and six randomized distractors.
- Eight held-out interventions, presented in a random order after the history. Their transition pairs are excluded from the history generator.
- Matched controls: blank reset; dose-preserving shuffled history; yoked history from another session; static response; shuffled intervention-response pairings; and a yoked response stream from another session.
- Response features: the public ten-value current_zone_profile and its change from the profile immediately before the held-out intervention. The state digest, event counters, and interpretive prose are provenance or implementation details, not scored responses.
- Session-level cross-validation holds out an entire source session at a time.

## Criteria under calibration

- **P:** compare held-out responses after uninterrupted history with responses after a new process restores a checkpoint. A separate blank restart tests the module's native persistence boundary. Checkpoint restoration is performed by the harness and is not counted as native persistence.
- **M:** test whether the held-out response profile identifies its own interaction-history class beyond reset, shuffled, yoked, and static controls. Shuffled history preserves event values while changing their order.
- **R:** decode the randomized held-out intervention from the source's response profile and compare with static, within-session shuffled-pairing, and cross-session yoked-response controls.

## Interpretation

This is a known-source instrument calibration. A pass can show that this assay detects the programmed behavior under these conditions. It cannot establish that the module is conscious, alive in a metaphysical sense, or connected to an Outside. A failed separation between live and controls is a measurement limitation or a negative result for this module; it is not rescued by changing the endpoint after seeing the output. Any confirmatory protocol will freeze its source families, features, thresholds, sample size, and analysis before new sessions are run.
