# GEO-G3 result: PASS

Registered at commit 5745101, run once: 240 new lineages, 32 probe tapes.
Numbers in `results/summary.json`, per-cell data in `results/cells.json`.

| rupture arm | G3 mean (95% CI) | probes above zero | G2 |
|---|---|---:|---:|
| OWN - SHUFFLED | +0.068 (0.060 to 0.076) | 32/32 | +0.052 |
| OWN - OTHER | +0.061 (0.055 to 0.068) | 32/32 | +0.057 |
| OWN - BLANK | +0.113 (0.099 to 0.129) | 32/32 | +0.122 |
| OWN - PASSAGES_ONLY | +0.035 (0.028 to 0.042) | 31/32 | +0.015 |

Mean OWN fidelity is 0.272.

## Comparators
- Canonical arm, OWN - OTHER = +0.000: without rupture, wounds are not a
  lineage's own. OWN - BLANK = -0.005.
- Canonical arm, OWN - SHUFFLED = +0.068 (per probe -0.042 to +0.171). G1 saw
  +0.122 and G2 -0.010: the effect is real on average and varies with the probe.
  It does not show individuality, since OWN - OTHER is zero.
- Existing strain memory, OWN - SHUFFLED = +0.019 (-0.006 to 0.046). G1's +0.088
  did not hold up.

## Limits
Passages open toward the input zone, so they record history by design. Probe and
development tapes come from one generator family. Nothing here measures viability
or creativity.
