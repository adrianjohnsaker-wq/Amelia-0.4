# Findings, graded against the record

Working document for framing the desire-flow / Numogram results. Each claim is graded by what the registered runs measured. Interpretive claims are labelled as such. Numbers are per event, novel viable amalgamations, unless stated.

## A. Established (registered, with CI)

| Claim | Evidence |
|---|---|
| Flow alone is productive: ~65 000 events per 10⁵ steps, and novel viable output without processing. | H0, confirmatory (seeds 8200–8249). C2 78.7 per 10⁵ steps, CI [68.2, 89.6]. |
| Processing adds novel viable amalgamations to the flow. | H1, confirmatory: C1 − C2 = +0.00279, CI [+0.00247, +0.00311]. Replicated on seeds 8330–8389 (+0.00233) and 8390–8449 (+0.00282). |
| The processing gain relative to flow is about 2.6–3.3 times, depending on seed set. | C1/C2: 3.3 (confirmatory), 2.6 (seeds 8330–8389), 3.3 (seeds 8390–8449). Report the range, not 3.3. |
| The degree-preserving shuffle (C5) gives more novelty than the canonical Numogram on that test. | Registered test, seeds 8330–8389: C1 − C5 = −0.00068, CI [−0.00102, −0.00034]. Confirmatory run (post hoc): −0.00031, CI includes 0. Report the registered test only; do not pool. |
| Opening the gate set raises novelty, with viability flat. | Registered, seeds 8390–8449: C7 − C1 = +0.01118, CI [+0.01061, +0.01172]. Viability 0.523 against 0.522. |
| Novelty rises with fan-out along the ladder. | Registered, seeds 8450–8569: orange 0.0042, intermediate (10 edges) 0.0085, 19-edge 0.0144, open 0.0161. Monotone, one ladder order. |
| The open gain survives coarser novelty definitions in absolute terms. | Zone-set +0.00089 (CI [+0.00080, +0.00098]); gate-set +0.01055 (CI [+0.01015, +0.01093]). Relative zone-set gain about 1.9×, against 3.8× exact. |

## B. Supported, with limits

- **"Fan-out drives novelty."** Monotone on one ladder order. Another order could give other intermediate levels. The open level is also the largest level tested; no level beyond it has been tested.
- **"The shuffle beats the canonical Numogram."** One registered contrast, with an effect of about 18% of the Numogram's rate. The shuffle keeps each zone's fan-out and changes only its targets. So the contrast isolates targets, not symmetry as such.

## C. Interpretation (not tested)

These come from the theory-fiction framing. They are hypotheses for testing, not results:

- The shuffle breaks closed loops and prevents attractor traps. **No modularity, path length, clustering or cycle measure has been computed.** This is the first thing to measure, on the same seeds, before the claim is made.
- The canonical diagram is "Oedipal", "Stratum", "over-coded", or its decimal symmetry "throttles" creativity. The shuffle changes several things at once (targets, cycles, local symmetry), so it cannot isolate symmetry.
- Desiring-production is "machinic enslavement" or "friction" that makes assembly possible. This is an interpretive mapping of the sparse bottleneck.
- Economy: "without increasing energy expenditure". **No energy or cost measure exists in the substrate.** Flow intensity is constant across conditions, but that is not an energy result.
- Significance levels such as p < 0.05 for the topology test. **The registered topology test reports CIs; it did not compute a permutation p.** Do not quote a p-value for it.

## D. Contradicted or not supported by the record (drop or revise)

1. **"Sparse constraint is necessary and is the source of novelty."** The open topology is not sparse (out-degree 2–8, mean 5.2) and gives the largest gain tested, +0.0112 over orange. Random processing (C6, 29 random gates) and shuffled processing (C5) also beat flow alone. The supported claim is that any processing we tested beats flow alone, and that more fan-out raises novelty. Sparsity is not shown to be the driver.
2. **"The Numogram's geometry throttles novelty."** The Numogram sits at the sparse end of every ladder we tested. Within the data, low fan-out explains its position better than decimal symmetry does. Decimal symmetry is not isolated by any test.
3. **"The 3.3× proves structural constraint is necessary."** Necessity needs an unconstrained or dense arm. We have no arm that removes constraint entirely. The complete graph (every zone to every zone, uniform weight) has not been run. Without it, "necessary" is not shown.
4. **"The shuffle unleashes the outside."** Unsupported as stated. It is a change in targets with fan-out fixed. It gives more novelty on one registered contrast. Nothing shows it reaches anything outside the Numogram's space.

## E. What would make the framing rigorous (pre-register each before running)

1. **Complete-graph control (necessity of constraint).** Processing with every zone wired to every other, uniform weights, same seeds. If it beats the open topology, the claim "sparse" must be dropped. If it does not, constraint is not the issue but fan-out is.
2. **Topological metrics on the same runs (mechanism for the shuffle result).** Modularity, mean shortest path, clustering, cycle count, for C1, C5, open and complete. Report whether novelty tracks any metric. Do this before stating the loop/attractor mechanism.
3. **Rewiring fraction β (Maslov–Sneppen degree-preserving swaps from canonical to shuffled).** Gives a dose-response curve for the shuffle effect. Register the β levels and the rewiring procedure before running.
4. **Energy or cost measure**, if any economy claim is kept. Otherwise remove the claim.

## F. Language to use

- Say "any tested processing adds novelty to flow" in place of "sparse constraint adds novelty".
- Say "novelty rises with fan-out on the tested ladder" in place of "structure throttles novelty".
- Say "the degree-preserving shuffle gives more novelty than the canonical topology on a registered test" in place of "the Numogram's symmetry is an Oedipal trap".
- Keep theory-fiction readings in a clearly labelled interpretation section, separate from the results.
