# GEO-G8 result

Registered at commit 6fb6c5f, run once. Numbers in `results/summary.json`.

Steps lived of 256 in world B:

| pattern | engine | moved | newborn | native | old wiring | hybrid - engine |
|---:|---|---:|---:|---:|---|---:|
| 0.5 | use-only | 79 | 123 | 124 | burden | +38 |
| 0.5 | outcome | 130 | 137 | 169 | burden | -13 |
| 0.5 | hybrid | 117 | 137 | 173 | burden | |
| 0.75 | use-only | 84 | 96 | 190 | burden | +32 |
| 0.75 | outcome | 111 | 108 | 198 | neither | +5 (ns) |
| 0.75 | hybrid | 116 | 111 | 216 | neither | |
| 1.0 | use-only | 109 | 88 | 234 | carries | +14 |
| 1.0 | outcome | 100 | 99 | 193 | neither | +23 |
| 1.0 | hybrid | 123 | 105 | 221 | carries | |

- By the registered rules she rebuilds and has recovered in all nine cells.
- Had she not died, the moved agent eats more than the newborn over the 256
  steps in all nine cells. Where old wiring is a burden on survival, it is
  therefore not through worse foraging overall.
- HYBRID beats both other engines only at level 1.0.

## Interpretation, not tested
The likely cost is upkeep: carried passages draw energy until they close unfed
(up to 40 steps), during the leanest period. Passage closure also makes rebuilding
easy by construction.

## Limits
She does not sense her energy or that the world changed. One family of worlds.
