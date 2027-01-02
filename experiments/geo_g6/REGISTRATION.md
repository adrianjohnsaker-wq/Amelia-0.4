# GEO-G6: Positive control, then G5 again in distinct worlds

## Why
G4 and G5 used niches that barely differ, so they may have had nothing
lineage-specific to adapt to.

## Worlds
Each niche has three favoured zones in its own order. From a favoured zone food
goes to the next with probability 0.9 plus a 0.01 floor on every zone; from any
other zone it goes to one of the three, 0.3 each. This replaces `niche` and is
the only change to the G5 code, which is imported.

Food value 2.0, by G5's rule applied to these worlds (blank agents only; 2.0 is
the bottom of the grid, where 12.9% of blank agents already survive).

## Stage 1: positive control
- 240 worlds, seeds 4600000-4600239, 16 runs of 256 steps each, no change of world.
- OWN_HAND: wired by hand for this world. Route channels eased to -0.9, a passage
  added where the route has none, and one passage from each other zone into the
  favoured three where none exists. Nothing is learned. Upkeep is charged and
  these passages never close.
- OTHER_HAND: the same construction for another world (fixed derangement).
- BLANK: a G5 blank agent, descriptive.
- PASS: OWN_HAND - OTHER_HAND in steps lived has paired bootstrap 95% CI lower
  bound > 0 (10,000 draws, seed 4609003) AND mean at least 20 steps.

## Stage 2: only if stage 1 passes
G5 exactly as registered in `experiments/geo_g5/REGISTRATION.md` (arms, five-part
gate, 128 steps home world then 128 changed), in these worlds, with lineage seeds
4700000-4700239 and bootstrap seed 4709003. The changed world has three other
favoured zones drawn independently.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
