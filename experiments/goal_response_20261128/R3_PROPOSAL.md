# GOAL-RESPONSE-3: a Cybergothic population as the partner (proposal, 30 November 2026; not registered; nothing built beyond a feasibility look)

You asked that the population follow the live lineage. This is the design I would register, with the evidence for it. It is a proposal to be corrected; nothing runs without your word (CLAUDE.md rule 1).

## Three lines

- **Adds if it works:** the first test in this line where the interface's own gates cannot model the partner. In GOAL-RESPONSE-2 the partner was a Numogram and 95% of the interface's skill was its own structure. A digit-string ecology has another substrate, its own energy economy and its own adaptation, so what the 0.4 Numogram predicts of it, and how many labelled episodes it needs to predict it, is organisation acquired from exchange: the core aim, measured as a learning curve.
- **A null would mean:** after the registered training the interface predicts the population's next zone no better than habit, or reads the policy by which it is cued no better than chance, with the size the study could have seen stated; or the population fails verification, which is void and not null.
- **Compute:** a population episode takes about 0.3 seconds for its 24 units of model time; a block of twelve with all its arms is about a minute; the training episodes (200 for each of four policies) a few minutes; one job, no matrix, no provider call (the relay is a separate stage and needs a valid key).

## What the feasibility look found (unregistered; `feasibility/population_partner_look.py`)

The partner is a world of 36 founders (`create_world`, engine r7, copied into `experiments/cybergothic/engine_r7/`), advanced one unit of model time per step after a warm-up of 30. Each step the interface's zone is the cue; the partner's answer is the zone where its agents harvested most in that unit; that zone is the cue the interface receives (+0.35 on its exit), as in GOAL-RESPONSE-2. Over 100 episodes of 24 steps, the information that the interface's zone adds to the partner's next zone beyond its last (the pooled corrected measure used for the lineage):

| Channel | Live | Uncued | Yoked | Answers in the cued zone |
|---|---|---|---|---|
| A nutrient pulse of 1.0 on the rich channel of the interface's zone | **+0.276 bits, above every shift** | +0.017, not above | +0.005, not above | 36% of steps |
| The same at 3.0 | +0.268, above | +0.017, not above | +0.008, not above | 35% |
| Eight corpse fragments of its own kind into the interface's zone (the engine's native exchange) | +0.013, not above | +0.017, not above | -0.009, not above | 8% |

So the population is two-way through the nutrient channel and not through fragments at this dose (the same as the earlier dyad looks in Orange). The effect is an order of magnitude larger than the lineage's, because a population of foragers harvests where it is fed. That is its contingency and its limit: the answer is the environment's feeding, and the population does not appear to hold a stance of its own.

## The design I would register

- **Interface A and the loop:** as GOAL-RESPONSE-2 (the 0.4 Numogram, κ_A = 0.35, 24 steps, a Time-Circuit start, the Warp absorbing as primary and re-seating as secondary, the same isolation, commitments and sealing).
- **Partner B:** a population world. The cue is delivered as a nutrient pulse of 1.0 on the rich channel of a zone chosen by a private **policy** committed by hash: *attend* (the interface's zone), *complement* (its syzygy, 9 minus the zone), *avoid* (1.0 removed from the interface's zone), *indifferent* (nothing). As in the lineage the policy is ours; what the population does with it is its own ecology. The answer is the zone of greatest harvest in the unit (ties to the lowest, no harvest keeps the last).
- **Readers.** There is no reference model of a population, so the readers are **learned**: a table of next-zone distributions given the last zone, the cue and the policy, fitted on labelled training episodes of the same family, with smoothing; the same hidden-Markov filter as before; the interface reads the answer through its own field (the cue changes its row at exactly one exit) and through its sampled path. Habit, uniform, the structure-only reader (fitted on the indifferent policy only) and the symbols reader (sees the zones) as before. The partner's own virtual has no exact form for a population, so it is replaced by the best learned reader at the largest training volume.
- **The learning curve (the new measure).** Next-response bits a step, and stance accuracy, as a function of the number of labelled training episodes per policy (0, 10, 25, 50, 100, 200): how much organisation the interface acquires from exchange, and how fast. The estimates are made on held-out test episodes at every volume.
- **Arms, blocks, codes, controls:** as GOAL-RESPONSE-2 (live, circle, uncued, yoked, delayed, shuffled, content-scrambled, no signal, mirror, noise; four blocks of twelve; S0 and Z first, void if either fails; C and U as before; cap I5; "built other"; the pandemonium lemur layer descriptive).
- **Detectability** stated before the run from the training episodes. **Thresholds:** none.

## What I need from you

1. **Yes or changes** to the design above, in particular the policies (is "avoid" as depletion acceptable?) and the learning-curve volumes.
2. **The dose:** 1.0 (the look) unless you say otherwise.
3. **A replication of GOAL-RESPONSE-2** first or alongside (new seeds, a new registered study; two minutes)?
4. The relay key and the blind reviewer, as before.

Default if you say nothing: I build GOAL-RESPONSE-3 as above, run its pilot on the study branch of the same name pattern (`goal-response-3-20261130`), and stop at the registration for your word before sealing.
