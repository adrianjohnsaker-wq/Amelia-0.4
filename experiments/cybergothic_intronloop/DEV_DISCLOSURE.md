# INTRON-LOOP-1: what was run before registration

All on 22 December 2026. **Every quantity the registration predicts was seen on development seeds (215099901 to 215099940) before the claims were written.** SEL-1 and POP-1 results for the natural populations were also known, as was a post-hoc audit of SEL-1 (`../cybergothic_intronsel/post_hoc/CHANNEL_AUDIT.md`) that listed demographic feedback as an untested candidate.

## Runs

1. **INTRON-POP-2 development** (hazards removed from time zero; up to 40 seeds). Set aside; see the question above.
2. **Switch probe** (`dev/switch_probe.py`, which imports the set-aside POP-2 harness and is kept as a record only; 40 seeds, switch at 120, read to 360). Arms: code kept; off; numbers equalised by killing with corpses; both; off from time zero. Silent over active at 240, hybrid / canonical: kept 1.49 / 1.75; off 1.45 / 1.67; equalised 1.04 / 1.04; both 0.98 / 0.96; off from start 0.94 / 1.09.
3. **Size probe** (`dev/probe.py`, `dev/probe_*.json.xz`, 40 seeds, switches at 60 and 120, earlier harness without `off_match`). It first showed Φ for halving as small and positive in hybrid and near zero in canonical, and negative for quartering in canonical with the switch at 60. The script does not run against the frozen harness.
4. **Final harness** (`dev/dev40_*`, 40 seeds), below.

## Final harness, 40 seeds: estimate and 95% interval

| Switch, read | Topology | R_T | R_off | K | Φ half | Φ quarter |
|---|---|---|---|---|---|---|
| 120, 240 (primary) | hybrid | 0.27 | 0.37 [0.19, 0.58] | 0.01 [-0.24, 0.26] | 0.15 [0.04, 0.27] | 0.12 [-0.02, 0.26] |
| 120, 240 (primary) | canonical | 0.37 | 0.52 [0.12, 0.93] | -0.06 [-0.28, 0.15] | 0.04 [-0.11, 0.20] | -0.11 [-0.28, 0.05] |
| 120, 360 | hybrid | 0.27 | 0.42 [0.16, 0.73] | 0.10 [-0.28, 0.48] | 0.18 [-0.02, 0.38] | 0.09 [-0.15, 0.30] |
| 120, 360 | canonical | 0.37 | 0.52 [0.00, 1.03] | 0.23 [-0.10, 0.54] | 0.03 [-0.20, 0.27] | -0.34 [-0.56, -0.15] |
| 60, 180 | hybrid | 0.19 | 0.26 [0.02, 0.53] | -0.08 [-0.30, 0.14] | 0.13 [-0.04, 0.30] | 0.10 [-0.06, 0.27] |
| 60, 180 | canonical | 0.25 | 0.26 [-0.05, 0.58] | 0.22 [0.00, 0.45] | 0.09 [-0.09, 0.27] | -0.29 [-0.49, -0.10] |
| 60, 300 | hybrid | 0.19 | 0.15 [-0.20, 0.55] | -0.28 [-0.65, 0.11] | 0.09 [-0.18, 0.36] | -0.28 [-0.52, -0.05] |
| 60, 300 | canonical | 0.25 | 0.02 [-0.39, 0.45] | 0.27 [0.02, 0.56] | -0.10 [-0.37, 0.13] | -0.55 [-0.87, -0.29] |

At the primary times, R_off - R_T was 0.10 [-0.06, 0.26] hybrid and 0.14 [-0.11, 0.42] canonical: **the rise in the ratio after the code is removed is not established at 40 seeds.** R_keep - R_off was 0.02 [-0.12, 0.17] and 0.05 [-0.21, 0.29].

**What weighs against a loop.** In three of the late readings of quartered populations (both topologies with the switch at 60 read at 300, and canonical with the switch at 120 read at 360), the smaller population grew more per head than the full one, which is the reverse of positive feedback. Most of R_off is already present at the switch.

**Power.** Scaled to 1,000 seeds, half-widths are about 0.04 to 0.08 for R_off, 0.05 for K, 0.02 to 0.03 for Φ, and 0.03 to 0.05 for the two differences.

**Choices made after seeing development data:** switch at 120 and reading at 240 as primary; halving, not quartering, as the registered size change; the predictions; the margin (carried over from the POP-2 draft); the reading rules.
