# GEO-G7: Use-only ground across pattern strengths

## Questions
1. Does a use-only lineage's own history beat a stranger's and a random one, or
   did G6's use-only agent win only by holding more passages?
2. Is use-only the better engine than outcome shaping?
3. How much pattern must a world have before history pays?

## Worlds
Level L in {0, 0.25, 0.5, 0.75, 1}: each transition row is (1-L) uniform + L
times the G6 world's row. L = 0 is identical noise for every lineage and is the
negative control. L = 1 is G6.

## Engines
- USE_ONLY: every use of a gate scars it; meals do not ease it. Passages still
  open toward sensed food and stay open only while meals refill them.
- OUTCOME: G5's shaping.
Mechanism constants are G6's at every level (scar rate 0.2, passage credit 2.0,
upkeep 0.05). Only the energy a meal gives changes with level: the smallest value
on a 0.1 grid from 1.1 at which 10% of blank use-only agents survive
(`--calibrate`, seeds 998000-998063): 3.4, 3.2, 2.9, 2.4, 2.0.

## Procedure
240 lineages, seeds 4800000-4800239, same at every level. 256 development steps,
then 16 test worlds of 128 home + 128 changed steps. Arms per engine: OWN,
OTHER (fixed derangement), RANDOM_RUPTURE, BLANK, SHUFFLED (2 draws).
Paired bootstrap over lineages, 10,000 draws, seed 4809003.

## Decision rules
- History pays at a level, for an engine, if OWN - OTHER and OWN - RANDOM_RUPTURE
  each have 95% CI lower bound > 0 and mean >= 10 steps.
- Negative control: history must not pay at L = 0. If it does, the harness is
  suspect and no level is interpreted.
- The pattern threshold is the lowest level from which history pays at every
  higher level.
- At a level, an engine is better if the CI of USE_ONLY own - OUTCOME own
  excludes 0.

Intervals are not corrected for the number of levels.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
