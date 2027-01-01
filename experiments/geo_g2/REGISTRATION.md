# GEO-G2: Strata with rupture

## Question
GEO-G1 failed: every lineage was scarred in much the same place, the closed
{3,6} Warp. If accumulated damage can force a new passage, do lineages acquire
scars that are their own?

This design was chosen after seeing G1. It uses new seeds and a new probe.

## Mechanism
G1 strata unchanged (rate 0.05, cap 0.9). In addition, when a used gate's scar is
at least 0.5, its source zone has not ruptured before, and the sensory input zone
at that moment is neither the source nor already one of its targets, one new gate
opens from the source to the input zone. It has the mean flux, permeability and
resistance of the 29 canonical gates and no scar. At most one rupture per zone.
Passages never close.

## Procedure
- 240 lineages, seeds 4200000-4200239, 256 development steps (P3.17 tapes as G1).
- Shared 64-step probe (matrix 4209001, sample 4209002) from zone 1. Strata and
  rupture stay active.
- Wound = scars plus ruptured passages. Fresh hosts receive:
  - OWN: the donor's wound;
  - SHUFFLED: scar values permuted across the donor's gates, and each passage
    retargeted at random to a zone its source does not already reach (8 draws);
  - OTHER: another lineage's wound, intact (fixed derangement);
  - BLANK: nothing.
- CANONICAL arm: the same seeds and probe with rupture off (G1 strata).
- Fidelity = share of probe steps on which host and donor choose the same zone.

## Gate (all three, rupture arm)
1. OWN - SHUFFLED: paired bootstrap 95% CI lower bound > 0.
2. OWN - OTHER: paired bootstrap 95% CI lower bound > 0.
3. Mean OWN - SHUFFLED >= 0.05.

Bootstrap: 10,000 draws, seed 4209003.

## Descriptive only
BLANK and OWN - BLANK; the CANONICAL arm; PASSAGES_ONLY hosts (passages without
scars); ruptures per lineage; donor Warp occupancy; distinct OWN probe paths.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.
