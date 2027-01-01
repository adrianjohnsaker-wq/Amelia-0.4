# GEO-G5: Outcome-shaped ground and costly wiring

## Central aim
ALife: does she adapt and persist?

## Question
If channels are shaped by whether they fed her, and wiring costs energy, does a
lineage's own history keep it alive longer than a stranger's or a random one?

## Changes from G4
- Each gate has s in (-1, 1). A meal through it: s <- s - 0.2 (1 + s). Hunger:
  s <- s + 0.2/(gain-1) (1 - s), so a channel feeding at the break-even rate
  stays neutral. Resistance goes from base toward 0.9 (s > 0) or 0 (s < 0).
- Each passage costs 0.05 energy per step. It holds credit of one meal (gain),
  loses 0.05 per step, is refilled by a meal through it, and closes at zero.
  A zone may rupture again once its passage has closed.
- Rupture as before: scar of the used gate at least 0.5, toward the sensed food.
- Food is scarcer: gain 3.0, the smallest step of 0.1 from 2.0 at which 10% of
  blank agents survive (`--calibrate`, blank only, seeds 995000-995063).

## Unchanged
World (128 steps home niche, 128 changed), energy 20, cost 1 per step, 256
development steps with no energy limit, 16 worlds per lineage.

## Procedure
240 lineages, seeds 4500000-4500239. Test agents from zone 1, all learning on:
OWN, BLANK, OTHER (fixed derangement), SHUFFLED (4 draws: s permuted, passages
retargeted), RANDOM_RUPTURE (grown with passages to random zones),
OUTCOME_BLIND (grown and living with meals ignored by the ground; wiring still
costs and pays), CANONICAL (no shaping, no rupture).
Primary: steps lived. Paired bootstrap over lineages, 10,000 draws, seed 4509003.

## Gate (all required, steps lived)
1. OWN - BLANK, 2. OWN - SHUFFLED, 3. OWN - OTHER, 4. OWN - RANDOM_RUPTURE:
   95% CI lower bound > 0.
5. Mean OWN - BLANK at least 10% of BLANK's mean.

## Descriptive only
OWN - OUTCOME_BLIND, OWN - CANONICAL, survival share, meals before and after the
change, mean passages open.

## If it fails
The conclusion is that adaptation does not come through this wiring, and the next
design should put learning somewhere else.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
