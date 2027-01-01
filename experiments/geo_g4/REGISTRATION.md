# GEO-G4: Stakes and a changing world

## Central aim
ALife: does she adapt and persist?

## Question
Does a lineage's own history (scars and ruptured passages) keep it alive longer
in its world, once that world matters and then changes?

## World and stakes
- Each lineage has a niche: a P3.17 Markov matrix (seed*17+11) over the ten
  zones, giving where food is at each step. She senses the food zone as input
  before moving and eats only if she lands on it.
- Energy starts at 20, each step costs 1, a meal gives 3.17. At zero she dies.
  3.17 makes a blank agent break even on average; it was set with `--calibrate`
  (blank agents only, seeds 993000-993063).
- A test world is 128 steps of her own niche (new sample), then 128 steps of a
  different matrix (seed*17+13).

## Procedure
- 240 lineages, seeds 4400000-4400239. Each grows up 256 steps in its niche with
  no energy limit (G2 mechanism, constants unchanged).
- Test: 16 worlds per lineage. Fresh agents from zone 1, strata and rupture
  still active:
  OWN (own wound), BLANK, OTHER (another lineage's wound, fixed derangement),
  SHUFFLED (4 draws, as G2), CANONICAL (no wound, rupture off),
  RANDOM_RUPTURE (grown in the same niche with passages opening to a random zone).
- Primary measure: steps lived out of 256, averaged over worlds per lineage.
  Paired bootstrap over lineages, 10,000 draws, seed 4409003.

## Gate (all required, steps lived)
1. OWN - BLANK: 95% CI lower bound > 0.
2. OWN - SHUFFLED: 95% CI lower bound > 0.
3. OWN - OTHER: 95% CI lower bound > 0.
4. Mean OWN - BLANK at least 10% of BLANK's mean.

## Descriptive only
OWN - RANDOM_RUPTURE; OWN - CANONICAL; BLANK - CANONICAL (does plasticity during
life help); share surviving all 256 steps; meals before and after the change.

## Limits stated in advance
Passages open toward the sensed food zone, so some benefit in the home niche is
expected. The world does not react to her. She does not sense her own energy.
Scars are not shaped by success or failure.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
