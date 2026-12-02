# Part 2 — desire composes; the Numogram's relational structure shapes composition and emergence (DRAFT, not sealed)

Builds on Part 1 (`../desire_flow_v5/`): desire is a positive flow (H0 supported), and processing adds novel viable output over flow alone (H1 supported). Part 1's null on the Numogram's specific topology is the starting point for Part 2, not something Part 2 undoes.

## Three requirements, and how this design meets each

1. **A measure that reads zone semantics.** The Numogram's relations from P3.22 and P3.25 are used as the measure: SC (syzygy then current), CS (current then syzygy), SG (syzygy then gate), GS (gate then syzygy). Each edge carries its Numogram relation labels, derived from `FullNumogram.py`: syzygy if the target is `9 − source`, current if the target is `|2·source − 9|`, gate if the target is `digital_root(source(source+1)/2)`. 24 of the 29 gates carry at least one label; 5 are unlabelled ("other").
2. **Controls that break semantics but keep the degree profile.**
   - `type_scr`: relation labels permuted among edges of the same admissibility class (syzygy/current edges among themselves; the rest among themselves). Edge set, degrees, and the processing weights are identical to the Numogram's; only which relation type sits on which edge changes.
   - `topo_shuf`: degree-preserving rewire of the non-loop gates, with each gate's labels carried along.
3. **An operational definition of emergence.** Desire composes an amalgamation `C = A + B` by joining two existing items A and B at a gate junction (A's last zone to B's first zone). `C` is **emergent** if the junction creates a Numogram relation (SC, CS, SG or GS) that neither parent `A` nor `B` contains at any consecutive pair. Emergence is measured per 10⁵ steps.
4. **Processing shapes what desire composes.** When choosing the child `B`, the Numogram's admissibility weights the candidates: a junction whose relation is syzygy or current has weight multiplied by `1 + β` (β = 2). Under `none`, β = 0, and composition is unshaped.

## Conditions

| Cell | Graph | Labels | β |
|---|---|---|---|
| numogram | orange (29 gates) | Numogram | 2 |
| none | orange | Numogram | 0 (flow alone composition) |
| type_scr | orange | admissibility-preserving permutation | 2 |
| topo_shuf | degree-preserving shuffle | carried with gates | 2 |

Pool cap C_WS = 400 (FIFO). Maximum item length 5 zones. Desire parameters as in Part 1 (`b0 = −1`, `b1 = 0.1`, `λ = 0.02`, `γ = 0.5`), with the intensity `I` advanced on each successful composition.

## Feasibility (design phase, `feasibility.py`; not for inference)

Ten seeds, 8300–8309, emergent per 10⁵ steps:

| Cell | Mean | SD |
|---|---|---|
| numogram | 1 142 | 43 |
| none | 855 | 236 |
| type_scr | 1 318 | 117 |
| topo_shuf | 1 320 | 151 |

Numogram − type_scr: +175 on average, negative on one seed of ten.

These seeds are exposed by the feasibility run and are excluded from the pilot and confirmatory seeds below.

## Prediction stated, not hidden

The aim predicts that the Numogram's typing produces **more** emergence than a semantics-breaking control. The feasibility run points the other way: the Numogram's coherent typing produces **fewer** new junction relations than the scrambled typing. The confirmatory hypothesis is registered in the aim's direction, and a reversal is reported as reversed. The feasibility result is not a reason to register the opposite hypothesis.

## Candidate gates (to be fixed before sealing)

- G1: numogram − type_scr differs on emergence, CI excludes 0 (either direction).
- G2: numogram − none differs on emergence, CI excludes 0.
- G3: numogram emergence ≥ 100 per 10⁵ steps.
- G4: at least 80% of composed items are distinct within each run.

## Candidate hypotheses (confirmatory)

- **H_E:** numogram − type_scr on emergence > 0. (Primary.)
- **H_P:** numogram − none on emergence > 0.
- **H_T:** numogram − topo_shuf on emergence > 0.
- Descriptive: novelty, events, junction admissibility fraction, and distinct items.

## Seeds (proposed, not yet allocated)

- Pilot: 8330–8349 (fresh; 8300–8309 exposed by feasibility).
- Confirmatory: 8350–8429.

## Open for the operator before sealing

1. Confirm the predicted direction of H_E, knowing the feasibility points the other way.
2. Confirm the four candidate gates, or change them.
3. Confirm the seed allocation.
4. Note: processing now changes the flow itself. Composition success advances the intensity `I`, so event counts differ across conditions (feasibility: 55 585 for `none`, 51 830 for `numogram` per 10⁵ steps). That is the intended mechanism of Part 2, but Part 1's event-identity check no longer holds, and this should be recorded as a deliberate change.
