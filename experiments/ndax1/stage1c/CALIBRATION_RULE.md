# Stage 1c calibration rule (committed before the pilot runs)

Pilot seeds: **3900–3903** (disjoint from the confirmatory range 3000–3049, which is never reused).
Pilot cells: true and shuffled core × five viability arms. Acceptance is unchanged across arms.

Yield = pooled amalgamations per accepted connection on the **true core** (`sum ia_count / sum accepts`), computed for each viability arm over the four pilot seeds.

**Bite rule, per axis** (activation: arms act_strict, act_lax; affordance: arms aff_strict, aff_lax):
the axis *bites* if at least one of its two arms changes yield relative to moderate by a factor of **≥ 2** in either direction, i.e. `max(y_arm/y_mod, y_mod/y_arm) ≥ 2` for at least one arm.

**Extension (applied once, only to a non-biting axis):**
- activation: strict cutoff × 2.0 (ACT = 0.70), lax cutoff × 0.25 (ACT = 0.0875)
- affordance: strict cutoff capped at 0.95 (AFF = 0.95), lax cutoff × 0.25 (AFF = 0.125)

The extended arms are registered in REGISTRATION_1c.md before the confirmatory run. Only one extension is permitted. If an axis still does not bite after extension, it is reported as a non-biting axis and its arms are interpreted as nulls, not as evidence about viability.

The pilot is used only for this rule. No pilot yield is reported as a finding.
