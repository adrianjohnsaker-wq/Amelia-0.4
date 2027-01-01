# GEO-G4 result: FAIL

Registered at commit f8440b3, run once. Numbers in `results/summary.json`.

| agent | steps lived of 256 | survived all |
|---|---:|---:|
| canonical map, no plasticity | 70 | 0.2% |
| blank, plastic | 113 | 25% |
| own wound, shuffled | 233 | 85% |
| another lineage's wound | 240 | 90% |
| random-rupture wound | 241 | 90% |
| own wound | 242 | 91% |

- OWN - BLANK = +129 steps (125 to 133): passes.
- OWN - SHUFFLED = +9.3 (6.9 to 11.7): passes.
- OWN - OTHER = +1.9 (-1.1 to 4.8): **fails**.
- OWN - RANDOM_RUPTURE = +0.8 (-2.1 to 3.7): direction toward sensed food adds
  nothing detectable to survival.

Rupture keeps her alive. Her particular history does not: any grown set of
passages does about as well.

## Limits
Wounded agents are near the 256-step ceiling, which compresses differences in
survival. Meals show only a small home advantage over OTHER (+1.1 of 45 before
the change, +0.4 after). Passages are free and scars ignore outcomes.
