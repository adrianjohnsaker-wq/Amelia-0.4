# Pilot 3 report (DESIGN_V3.md): κ = 13.6, feedback η = 1.0, gate-return primary

Design-phase pilot, one run, seeds 902000–902999, paired across cells. Not a registered test. No interaction estimate is reported. Output: `pilot3_output.txt`. Analyser: `analyze_pilot3.py`.

## Gates (set before generation, unchanged)

| Gate | Result | Pass rule | Outcome |
|---|---|---|---|
| M1 feedback (η = 1.0 vs 0) changes walks | 18.7% (info absent), 19.5% (info present) | ≥ 20% both | **fail**, by 0.5 and 1.3 points |
| M2 information changes walks | 30.3% (feedback off), 29.5% (feedback on) | ≥ 20% both | pass |
| M3 no degeneracy | SD ≈ 0.19 in every cell; no stalls | all | pass |

**PILOT 3: FAIL.** Per DESIGN_V3.md, no registration may be written from it. The threshold is not moved after seeing the result.

## Context (not decisions)

- κ = 13.6 changes the primary a great deal: gate-return with κ = 13.6 and feedback on is 0.262 at κ = 1 and 0.234 at κ = 13.6 (dose effect −0.028, CI −0.042 to −0.014). The coupling strength is a strong lever on the walk.
- Feedback (η = 1.0 vs 0) on the primary: +0.0010 (CI −0.0028 to +0.0048) with information present; +0.0004 (CI −0.0036 to +0.0048) absent. Negligible.
- Information on the primary: +0.0045 and +0.0039, both CIs spanning zero.

## Reading

- At κ = 13.6 the walks change in about 19% of cases when feedback is switched on. This is a stable fraction, not sampling noise: M1 is a fraction of 1,000 paired walks, and the estimate is within a point of the gate.
- κ moves the walk much more than η does. This suggests that the walk's response to activation runs through κ and the transfer rule's η has only a small role at this level.

## What I am not doing

- I am not raising the M1 threshold to 18% or lowering it to pass. That would be fitting the gate to the pilot.
- I am not running a pilot 4 on new seeds with the same design. The measured fraction is already precise, so more items would not change the answer.

## Options for the operator

1. **Redefine the loop-closure factor**, with a stated criterion, as κ on versus κ off (κ = 0 at η = 1.0). The activation memory still runs; the walk only sees it when κ > 0. This closes the loop at the coupling, where the walk responds to activation, and it is a factor the design can manipulate. It needs its own registered gate and a pilot before any registration. Its effect on walks is expected to be large, so its gate is unlikely to be the constraint.
2. **Accept the feedback factor as weak** and report the design as testing information's co-determination only. Not the core claim, so not recommended.
3. **Return to the v5 processing**, where feedback runs through learned couplings W_p. Its feedback strength is unmeasured here.

No further runs until you choose. My recommendation is option 1, because it closes the loop where the walk actually responds, and I would define it in a design note before any pilot.
