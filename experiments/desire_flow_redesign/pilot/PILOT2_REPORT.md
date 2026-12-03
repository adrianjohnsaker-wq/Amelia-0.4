# Pilot 2 report (DESIGN_V2.md): feedback at η = 1.0, gate-return primary

Design-phase pilot, one run, on seeds 901000–901999. Not a registered test. No interaction estimate is reported. Output: `pilot2_output.txt`. Magnitude diagnostic: `diag_flow_magnitude.py`.

## Gates (set before generation)

| Gate | Result | Pass rule | Outcome |
|---|---|---|---|
| M1 feedback (η = 1.0 vs 0) changes walks | 2.0% (info absent), 2.6% (info present) | ≥ 20% both | **fail** |
| M2 information changes walks | 37.0% (feedback off), 37.0% (feedback on) | ≥ 20% both | pass |
| M3 no degeneracy (primary SD > 0, no stalls) | SD ≈ 0.21 in every cell; no stalls | all | pass |

**PILOT 2: FAIL.** Per DESIGN_V2.md, no registration may be written from this pilot.

## Context on the primary (not decisions)

- Gate-return rate by cell: about 0.27 in every cell.
- Feedback (η = 1.0) effect on gate-return: −0.0015 (CI −0.0031 to −0.0001) with information present; −0.0009 (CI −0.0024 to +0.0002) absent. Both are negligible.
- Information effect on gate-return: +0.0086 (CI +0.0003 to +0.0161) with feedback on, +0.0092 (CI +0.0016 to +0.0171) with feedback off. Information registers on the primary now. Feedback does not.
- Dose arm (η = 0.12): −0.0001, CI −0.0002 to 0.0000. Inert, as in pilot 1.

## Why feedback is inert here (magnitude diagnostic, 200 items, 11,343 live edges)

- Mean activation gap along the walk's traversed gates: 0.076 (95th percentile 0.32). 45% of edges have a positive gap.
- Mean score on live edges: 1.03.
- So κ·flow is about 7% of the score on average, and up to about 30% on the largest gaps. Weights move by a few percent, which changes a walk only where a random draw falls near a boundary.
- η does not change the size of the gap that κ multiplies. It only changes how fast activation moves. At η = 1.0 the transfer is already at its non-overshoot limit, so the walk's sensitivity to feedback is set by κ, not η.

## What this rules out, and what it does not

- Ruled out: η alone, within its non-overshoot range, as a lever on the walk in this implementation.
- Not ruled out: the information effect on the primary, which passes M2 and registers on gate-return. Not ruled out: a feedback effect at larger coupling κ.
- The next lever is the coupling κ, which the mechanism already defines as the strength of activation's effect on the walk. Raising κ is a new registered factor, not a change to η. This report does not choose κ.

## Decision needed

The walk gives M2 (information) but not M1 (feedback). Options for the operator:

1. **Raise κ as a registered factor**, with a stated criterion, for example κ such that the mean κ·flow equals the mean score (about 13 on this diagnostic). Then pilot once more on fresh seeds.
2. **Accept the null on feedback in this implementation.** The design would then test information's co-determination only, which is not the claim. Not recommended.
3. **Return to the v5 processing**, where feedback is through learned couplings W_p rather than activation. It may carry more feedback. This means returning to an earlier mechanism and checking its sensitivity.

No further runs until you choose.
