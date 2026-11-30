# GOAL-RESPONSE-3T (tissue partner), branch goal-response-3t-20261130

Named 3T because goal-response-3-20261130 already holds the sealed Cybergothic GOAL-RESPONSE-3 study.

Status: development only. Nothing is registered, sealed or run. No sealed result exists.

- GR3_DESIGN.md: design v1 (not registered).
- GR3_AMENDMENTS.md: amendments from development (V2 and V3 redefined; tissue noise as a declared parameter; strength calibration).
- calib_tissue.py: strength calibration against the GR2 partner's measure (conditional information, bits a step, minus circular-shift surrogates).
- verify_tissue2.py: V2 (share of steps where the cue changes the response). Its first V3 is superseded.
- verify_tissue3.py, paired_v3.py: V3 with the noise-matched paired null and bootstrap interval.
- sweep_noise.py: divergence against noise level.
- tissue_look.py: first development look, superseded (summed |dV| is invariant to the driven cell; unpaired surrogate not used).

Development seeds (5000 to 9000 range) were used for calibration and checks. The registered run must use fresh seeds.
The language relay is not part of GR3T development.
