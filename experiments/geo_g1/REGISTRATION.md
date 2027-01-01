# GEO-G1: Strata

## Question
If repeated flow leaves lasting, channel-specific damage, does WHERE the damage
sits carry a lineage's own history into its behaviour?

Stage 1 of the geotrauma outline. Demons and stakes are to be registered only if
G1 passes.

## Mechanism
The frozen P3.16 `DynamicNumogramProcess`, subclassed. Each gate has a scar s in
[0,1), starting at 0. After a gate is used: s <- s + 0.05 (1 - s). Scars do not
decay. Effective resistance = base + (0.9 - base) s. Topology is unchanged.

## Procedure
- 240 lineages, seeds 4100000-4100239. Each develops 256 steps on its own P3.17
  Markov tape (matrix seed*17+11, sample seed*31+7).
- Probe: one 64-step tape shared by all (matrix 4109001, sample 4109002),
  starting at zone 1. Strata stay active during the probe.
- DONOR: the developed lineage, whole state kept.
- Hosts are fresh processes given only part of the donor's state:
  - OWN: the donor's scars, each on its own gate;
  - SHUFFLED: the same scar values permuted across the 29 gates (8 permutations
    per lineage, averaged);
  - OTHER: another lineage's scars, intact (a fixed derangement);
  - BLANK: nothing.
- Comparator, the existing memory: lineages developed WITHOUT strata, hosts given
  zone strain and hysteresis, OWN against SHUFFLED (zone strain permuted, 8).
- Fidelity = share of probe steps on which host and donor choose the same zone.

## Gate (all three required)
1. OWN - SHUFFLED: paired bootstrap 95% CI lower bound > 0.
2. OWN - OTHER: paired bootstrap 95% CI lower bound > 0.
3. Mean OWN - SHUFFLED >= 0.05.

Bootstrap: 10,000 draws, seed 4109003.

## Descriptive only
BLANK fidelity; the comparator; number of distinct probe paths among OWN hosts;
Warp occupancy of the probe; share of total scar on the 3<->6 and self gates.

## Stated in advance
Scars enter route choice, so some advantage of OWN over SHUFFLED is expected by
construction. The gate tests its size and its specificity to the lineage.
{3,6} stays closed, so lineages may crowd there and agree for that reason.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
