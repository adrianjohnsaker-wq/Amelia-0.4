# GEO-G7 result

Registered at commit 3f3ea09, run once. Numbers in `results/summary.json`.
Food value differs by level, so compare agents within a level, not across.

| pattern | use-only: OWN - OTHER | outcome: OWN - OTHER | USE_ONLY own - OUTCOME own |
|---:|---:|---:|---:|
| 0 | -0.3 | +2.5 | -87 |
| 0.25 | +7.5 | +7.4 | -74 |
| 0.5 | +41 | +42 | -53 |
| 0.75 | +95 | +82 | -16 |
| 1.0 | +122 | +90 | +36 |

- Negative control holds: history does not pay at level 0 for either engine.
- History pays (against OTHER and RANDOM_RUPTURE) from level 0.5, both engines.
  At 0.25 the gains are above zero but small.
- Use-only history is its own: at level 1, OWN 223, OTHER 100, RANDOM 65. Passage
  counts differ somewhat (4.8, 5.3, 6.3), so upkeep is not exactly matched.
- Outcome shaping is the better engine at levels 0 to 0.75; use-only at 1.0.

## Not covered by the decision rules
Against BLANK, wiring grown in a weakly patterned world is a burden: at level 0,
BLANK outlives OWN by 84 (use-only) and 18 (outcome). Use-only OWN does not
beat BLANK until level 0.75; outcome OWN does from level 0.5.

## Limits
Recovery after a change of world is still not measured on its own: dead agents
eat nothing in the second half. One family of worlds.
