# Desire as a positive flow that creates connections and novel amalgamations, processed by the Numogram — Registration v5

## What is being confirmed

1. **Desire works as a flow.** Desire is a positive productive force. It produces connections (events) and amalgamations, and its couplings accumulate. It has no target and no reference to the Numogram.
2. **The Numogram's processing adds novel, viable amalgamations to that flow.** Processing transforms what desire produces and creates couplings through its learned tensors.

Both are tested on the sealed model below. Only the viability criterion differs from v4.

## What changed from v4, and why

v4 used flow-internal viability: an amalgamation was viable if every adjacent pair was endorsed by desire at all (`W_d > 0`). Under processing, desire endorses nearly every routed edge, so viability was about 0.99 and could not discriminate processed outputs. The v4 pilot (8120–8139) failed gate G-C for this reason, and the confirmatory run was not licensed.

**v5 viability criterion.** An amalgamation is viable if every adjacent pair `a → b` satisfies `W_d[a][b] ≥ θ`, where `θ` is the lower median of desire's nonzero coupling weights at the moment of production. Only desire's own graph enters `θ`.

**Properties, stated before any run:**
- **Processing cannot satisfy it by construction.** Processing never writes `W_d`. It satisfies the criterion only by routing through couplings that desire has endorsed strongly. That is an empirical question.
- **It is not neutral.** Flow alone samples its walks from desire's graph, so it is the condition most likely to pass. The criterion therefore favours the flow, and it is **conservative against the hypothesis**: processing must beat a flow the criterion favours. A positive result is strong evidence. A null is not evidence against the flow.
- **Not a saturated criterion.** Under the smoke test, viable fraction was 0.34–0.60 for processing, not 0.99.

## Model (unchanged from v4)

- **Pinned sources (byte-identical to `60bc57df`).** `Numogram.py` (SHA-256 `2e341b4a…df83`) and `FullNumogram.py` (SHA-256 `b6edbe76…bfb8`). Processing uses `TensorBasedNumogramSystem.transition`, which updates the learned `transition_tensor` and `zone_magnetism` on every traversed edge.
- **Desire (additive).** Intensity `I`; event probability `σ(b0 + b1·I)`. On an event: a raw amalgamation from a K-walk over `W_d + W_p`; desire endorses one pair `~ (W_t + ε)`; `I ← (1 − λ)I + γ`. Parameters: `T = 20 000`, `K = 4`, `ε = 0.05`, `b0 = −1.0`, `b1 = 0.1`, `λ = 0.02`, `γ = 0.5`, `κ = 1.0`, `lr = 0.01`.
- **Processing.** Output starts at the raw amalgamation's first symbol. Each next zone is drawn by `system.transition(cur)`, and each routed edge is written as a coupling `W_p[a][b] += κ`.

## Conditions (operator's six, plus diagnostic)

| Cell | Desire | Processing |
|---|---|---|
| C1 Full | on | Numogram (`orange`), live learning |
| C2 Flow alone | on | none |
| C3 Numogram alone | off | `orange` (zero by construction: no events) |
| C4 Both off | off | none (zero by construction) |
| C5 Flow + shuffled | on | degree-preserving rewire of the 29 gates |
| C6 Flow + random | on | 29 random gates, random weights |
| D1 (diagnostic) | on | `orange`, learning frozen. Not gated, not a hypothesis. |

**Desire ablation (recorded as implemented in v4, deviation 1).** Desire-off switches off the event process. The repository's desire affinity enters no productive dynamics at `60bc57df`, so it cannot be removed as §4.1 describes.

**Novelty (recorded as implemented in v4, deviation 3).** Exact-tuple identity on zone 4-grams. No substrate-native latent projection exists at `60bc57df`.

## Gates (pilot, fresh seeds 8142–8161)

The confirmatory run goes ahead only if all four pass. If any fails, it is not run and the failure is reported.

- **G-A (processing detectable).** Paired bootstrap 95% CI of C1 − C2 on novel viable per 10⁵ steps has a lower bound above 0.
- **G-B (topology detectable).** Paired bootstrap 95% CI of C1 − C5 on novel viable per 10⁵ steps excludes 0, either direction.
- **G-C (viability informative).** Mean viable per event lies in (0.05, 0.95) for both C1 and C2.
- **G-D (non-degenerate output).** Minimum distinct outputs across C1 runs is at least 50.

## Hypotheses (confirmatory, seeds 8200–8249)

Paired by seed; bootstrap 95% CI over seeds (10 000 resamples); sign-flip permutation p; Holm across H1–H5.

| ID | Contrast | Predicted | Role |
|---|---|---|---|
| **H0** | flow alone: novel viable per 10⁵ steps, one-sample | > 0 | Desire, as a flow, produces novel viable amalgamations. |
| **H1** | C1 − C2 | > 0 | **Primary.** Processing adds novel viable amalgamations to the flow. |
| H2 | C1 − C5 | > 0 | Topology specificity against a shuffled topology. |
| H3 | C1 − C6 | > 0 | Beyond random processing. |
| H4 | C1 − C4 | > 0 | Descriptive: C4 is zero by construction. |
| H5 | C2 − C4 | > 0 | Descriptive: C4 is zero by construction. |

**Limit on H0 and H4–H5.** C3 and C4 are zero by construction, so H4 and H5 are not informative. H0 is a one-sample test of the flow's productivity. It is confirmatory for the flow's existence only because desire-off produces nothing by definition. The substantive measures of the flow are events per 10⁵ steps and novel viable amalgamations per 10⁵ steps, both reported.

A hypothesis is **supported** only if its CI excludes 0 in the predicted direction after Holm correction. A significant reverse result is reported as **reversed**.

## Outcomes that count as negative

- H1 not supported: processing does not add novel viable amalgamations to the flow.
- H2 not supported: the Numogram's topology does not beat a shuffled topology.
- H3 not supported: processing is no better than random routing.
- H0 not supported: the flow does not produce novel viable amalgamations. This would be a result about desire as modelled.

Each is an acceptable result. No hypothesis is redefined after the run.

## Limits

1. **The viability criterion favours the flow** (see above). The test is conservative against the hypothesis, by design.
2. **Desire is a model**, additive, not a repository definition. The repository defines desire as affinity constants only.
3. **Novelty is exact-tuple identity**, not a latent projection (v4 deviation 3).
4. **The Numogram's learned process concentrates onto a small set of gates** when run alone (7 of 29 in a standalone walk). Under desire the walk uses all 29 gates.
5. **One parameter set.** Sensitivity was not tested.

## Disclosure

- The v4 pilots (8100–8139) and v4 gates are recorded. The v4 confirmatory run was not run. v4 is superseded by v5, and its viability criterion is replaced.
- Seeds 8140–8141 were used in one smoke test of the v5 viability line. They are excluded from the pilot (8142–8161) and from the confirmatory run.

## Seeds

- Pilot (gates): **8142–8161**.
- Confirmatory: **8200–8249**.
- Reserve: **8250–8269**, for one licensed extension.
