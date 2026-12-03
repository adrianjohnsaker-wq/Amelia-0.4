# Claims audit of the four-register findings

Audit of a draft framing (pasted, undated) against the sealed registers and their result documents: `REGISTER_1_RESULT.md`, `REGISTER_2_RESULT.md`, `REGISTER_3_RESULT.md`, `REGISTER_4_RESULT.md`, and the earlier `FINDINGS_FRAMING.md`. Each claim is marked as supported, qualified, unsupported, or contradicted. Interpretive readings are kept separate and labelled.

## Scope that applies to every claim

- One simulation model, one parameterisation (desire-flow v5 with the Numogram tensor processor). No result here is established for other substrates.
- Viability is defined by the v5 criterion on desire's own coupling graph. It is a modelling choice and the paper must state it.
- Novelty is exact-tuple identity on zone sequences (4-zone items).
- Seeds are sealed per register. Every result is a registered test or a labelled descriptive reading.

## Claim-by-claim

| Draft claim | Status | Basis and correction |
|---|---|---|
| Desire alone produces a baseline of novel viable output without gating. | Supported | C2 nvp 0.00137 per event on seeds 9210–9809 (register 4). |
| Processing increases viable novelty by 2.6×–3.3× across seed sets. | Supported, with the seed sets named | Per-seed-set figures from the earlier processing analyses. Quote the seed sets, not a single range without them. |
| Opening fan-out raises novelty with viability intact. | Qualified | Novelty rises (+0.0112 per event). Viability is roughly flat for open (0.527 vs 0.518), but "intact" is a reading of a small difference. |
| Complete graph maximises raw novelty and novelty per gate evaluation. | Supported | Register 1 (complete beats open and canonical on novel viable per event). Register 4: E 2.61 vs 1.04 (open) and 0.30 (canonical). |
| Complete graph collapses viability to about 0.16. | Supported | Viable per event 0.163 (register 4); 0.163 in register 1 range. |
| Topology is not needed to generate novelty; it is needed to preserve viability. | Qualified | Flow alone generates novelty (C2). Viability is lower for complete (0.163) and for shuffled (0.449) than canonical (0.516). "Needed to preserve viability" is a reading of those differences; the mechanism is not measured. |
| Degree-preserving shuffle beats canonical (+0.00068 in the topology test; +0.00054 endpoint in register 3). | Supported | Both estimates have CIs excluding 0 (register 1 and register 3). Register 2 gives +0.00051 on other seeds. |
| The shuffle boosts "viable novelty" across every seed set. | Qualified | Novel viable per event rises, but viable per event falls (0.516 to 0.449). The paper must report both. The phrase "viable novelty boost" hides the viability cost. |
| Rewiring is a step function, a phase transition, or a critical threshold at β = 0.25. | **Overreach** | Register 3 tested a linear slope on a five-point grid. Its primary is supported, but a step is a description of the descriptive means, not a registered test of discontinuity. The location of any threshold lies somewhere in (0, 0.25], since the grid has no points between. |
| Novelty "snaps to its full shuffled ceiling" by β = 0.25. | **Contradicted** | Complete graph has far higher novelty than shuffled (0.080 vs 0.005 per event). Shuffled is not a ceiling; it is the plateau reached on this path. |
| 57% of canonical edges rewired at β = 0.25 explains the step. | Supported as a measurement | Realised rewiring is descriptive. The nominal β maps non-linearly to the realised edge change, so β is a parameter of the construction and not a dose in edges. |
| Sparsity is a bottleneck: the Numogram is at the bottom of the novelty ladder because it is hyper-sparse (low fan-out), not because its decimal geometry does special work. | **Contradicted in part** | The degree-preserving shuffle keeps every zone's out-degree and still changes novelty (+0.00054). Fan-out per zone therefore does not account for the canonical gap. "Not because its geometry does work" is the opposite of what the shuffle result supports. The defensible wording: the canonical gap is not explained by out-degree alone. |
| The canonical Numogram is not an economical novelty generator. | Supported | Register 4 refuted the economy claim on gate evaluations. "Bottleneck" is an interpretation of that result. |
| Sparsity is necessary for novelty or efficiency. | Contradicted | The complete and open topologies give more novelty; the sparse topology is least efficient per gate evaluation. The draft's own claims matrix already rejects this. Keep the rejection. |
| Topological metrics (modularity, cycles, path length, clustering) do not explain seed-level variance. | Qualified | Register 2's null has power about 0.79 for ρ = 0.25, so it rules out only associations of about that size or larger. Say "no association detected at the registered power." |
| The data demolish "sacred geometry" and "frugal sparsity". | **Overreach** | The registers test degree, rewiring and fan-out in this model. They do not test a "sacred geometry" hypothesis, and the shuffle result shows the wiring matters beyond degree. Report what was tested. |
| The paper is "bulletproof against CS peer review" and the result is "undeniable". | **Overreach** | Remove. The findings are a single-model, pre-registered audit. Peer review will ask about generalisation, parameter sensitivity and the viability definition; the paper should address those, not claim immunity. |
| Deleuze & Guattari readings: the complete graph as a body without organs; psychotic noise; desiring-machine. | Interpretation | Keep in a labelled interpretation section. Do not present them as findings or as entailed by the registers. |
| To push toward open-ended creativity, increase fan-out and break canonical symmetry past β = 0.25. | **Untested prescription** | Register 3 shows one path in one model. Fan-out increase on another substrate is untested, and the register 1 trade-off (complete loses viability) argues against fan-out alone. State as a hypothesis for a later register. |

## Corrected claims matrix

| Domain | Supported | Not claimed |
|---|---|---|
| Flow | Desire alone yields novel viable output (C2). | That flow alone is inert. |
| Processing | Processing adds novel viable output over flow, 2.6×–3.3× by seed set. | That processing is necessary for any novelty. |
| Topology (fan-out) | Complete gives the most novelty and the least viability. Open raises novelty with viability roughly flat. | That fan-out alone explains the canonical gap. |
| Topology (wiring) | Degree-preserving rewiring of canonical raises novel viable per event; viability falls. | That the mechanism is any single graph metric. |
| Rewiring path | Endpoint effect replicates (register 2 and 3). Linear slope on five points is positive. Most of the difference is present by β = 0.25 on this grid. | A discontinuity, a threshold value, or a phase transition. |
| Economy | Canonical gives less novelty per gate evaluation than open or complete (register 4). | Energy or wall-clock cost. |
| Viability | Viability is lower for complete and shuffled than canonical in this model. | That topology is needed for viability in general. |

## Interpretation (labelled, not findings)

- The complete graph as a body without organs: a reading of the complete-graph result under Deleuze and Guattari's terms.
- Sparsity as a bottleneck: a reading of the economy refutation.
- The viability-novelty frontier: a reading of the register 1 and 4 trade-off.

## Open items for the paper

1. State the viability definition and its dependence on desire's coupling graph.
2. Report viability alongside every novelty result.
3. Report the β grid and realised edge change together, and do not describe a threshold location.
4. Run a registered test of discontinuity if a step is to be claimed (finer β grid, with a registered break-point model).
5. A fan-out-only control on the same model if the paper is to discuss fan-out as a cause.
