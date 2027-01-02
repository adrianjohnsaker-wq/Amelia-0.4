# GEO-G9: Hunger-driven molt

## Central aim
ALife: does she adapt and persist?

## Question
If low energy makes her shed unused passages early, does a move stop costing her
more than it costs a newborn, without losing her advantage at home?

## Mechanism
G8's HYBRID. New: she senses her energy. While it is below 10 (half the start),
every passage not fed on that step loses a further 0.2 credit, so an unfed
passage closes in about 8 steps instead of 40. Nothing changes during
development, which has no energy. She is not told that the world changed.

## Procedure
240 lineages, seeds 5100000-5100239, levels 0.5, 0.75, 1.0 with G7's food
values. Grown 256 steps in world A, then 16 runs of 256 steps in A (home, new
samples) and in B (moved), whole state kept, energy 20.
Arms: MOLT (sheds when hungry), PLAIN (G8 hybrid), ALWAYS (sheds fast whatever
her energy), MOLT_BLANK and PLAIN_BLANK (newborns). Steps lived; paired
bootstrap over lineages, 10,000 draws, seed 5109003.

## Gate, per level (all three)
1. Moved: (MOLT - MOLT_BLANK) - (PLAIN - PLAIN_BLANK) has CI lower bound > 0.
2. Moved: MOLT - PLAIN has CI lower bound > 0.
3. Home: MOLT - PLAIN has CI lower bound above -5 steps.
G9 passes overall only if all three levels pass.

## Descriptive only
MOLT - ALWAYS (does sensing need matter?), MOLT - MOLT_BLANK.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
