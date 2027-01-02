# GEO-G8: Raised in one world, moved to another

## Central aim
ALife: does she adapt and persist?

## Question
Moved to a new world with energy restored, does she rebuild faster than her old
wiring holds her back?

## Worlds and engines
G7's worlds at pattern levels 0.5, 0.75 and 1.0, with G7's food values (2.9,
2.4, 2.0). Engines, with G6's mechanism constants:
- USE_ONLY: every use wears a channel.
- OUTCOME: a meal eases the channel instead of wearing it.
- HYBRID: every use wears it, then a meal eases it at rate 0.1, half OUTCOME's.

## Procedure
240 lineages, seeds 4900000-4900239. Raised 256 steps in world A, then moved to
world B (independent route) with her whole state kept, energy reset to 20, from
zone 1, learning on. 16 runs of 256 steps in B.
- OWN: raised in A. BLANK: newborn. NATIVE: same lineage raised in B.
Behaviour does not depend on energy, so each run gives both steps lived and the
meals she would have eaten in each 32-step window had she not died.
Paired bootstrap over lineages, 10,000 draws, seed 4909003.

## Decision rules, per engine and level
- Old wiring CARRIES her if steps lived OWN - BLANK has CI lower bound > 0, and
  is a BURDEN if the upper bound < 0.
- She REBUILDS if the meal gap to NATIVE is smaller in the last window than in
  the first (95% CI of the reduction above 0).
- She has RECOVERED if OWN's last-window meals are at least 90% of NATIVE's.
- HYBRID is better if its OWN steps lived exceed both other engines' (CI above 0).
Intervals are not corrected for the number of comparisons.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
