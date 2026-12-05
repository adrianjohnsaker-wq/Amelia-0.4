# Paper blueprint (corrected against the claims audit)

Status: Registers 1–5 analysed. Register 5 (fan-out-only controls, seeds 9810–10209, sealed in `b5a37491`) is included in section 2.7. This blueprint is bound by `FINDINGS_CLAIMS_AUDIT.md`. Every empirical number is tied to the register document it comes from. Interpretation is confined to Act III.

## Language rules for the manuscript

- Use: "transition region in (0, 0.25]", "plateau on the β grid", "linear slope", "marginal economy", "novel viable per event", "viable per event".
- Do not use: "step function", "phase transition", "critical threshold", "ceiling", "bulletproof", "undeniable", "demolishes", "deterministic" (for routing), "modest" (for the viability drop), "dissolves" (outside Act III).
- Always report viability next to any novelty result.
- Name the register and seed set for every number.

## Act I. The question (engineering setup, with theory-fiction premise in one paragraph)

**Premise (labelled as framing):** the Numogram is a sparse routing diagram drawn from CCRU cybernetics and Deleuze and Guattari. Whether its specific wiring is an engine of open-ended novelty is an empirical question.

**Model.** The desire-flow v5 substrate. Desire is a positive flow with intensity I and event probability σ(b0 + b1·I). Each event produces a 4-zone item, and desire endorses a coupling graph. Routing is sampled: `TensorBasedNumogramSystem.transition` draws the next zone with `torch.multinomial` over topology-masked, learned probabilities, and updates those probabilities after each step. The routing is stochastic and learning.

**Conditions.**

| Cell | Processing | Purpose |
|---|---|---|
| C2 | none (flow alone) | baseline |
| C1 | canonical Numogram (29 gates) | the diagram as given |
| C5 | degree-preserving shuffle of C1 | same out- and in-degree, different wiring |
| C7 | open (canonical plus 21 second-order relation edges) | higher fan-out |
| CC | complete graph (100 edges) | maximal connectivity |
| W-path | β-rewiring from C1 (β = 0) to C5 (β = 1) | dose path (Register 3) |
| RC, RO | out-degree-matched random graphs (canonical, open) | fan-out-only controls (Register 5, analysed) |

**Outcomes.** Novel viable amalgamations per event (novelty, registered outcome). Viable per event (viability, reported with every novelty result). Gate evaluations per event (cost, Register 4).

**Viability.** Defined by the v5 criterion on desire's own coupling graph: each adjacent pair must reach the lower median of desire's nonzero weights. This is a modelling choice and the manuscript must state it.

## Act II. The four sealed registers (engineering results)

Each claim below is tied to the register that produced it. Numbers are on the stated seeds. Claims are scoped to this model.

### 2.1 Flow and processing gain

- Desire alone is productive: 65,051 events per 10⁵ steps (`CONFIRMATORY_REPORT.md`, C2).
- Flow alone yields novel viable output: 0.00137 per event on seeds 9210–9809 (Register 4, C2).
- Processing adds novel viable output over flow by 2.6×–3.3×, depending on seed set: confirmatory 8200–8249 (3.3), 8330–8389 (2.6), 8390–8449 (3.3) (`FINDINGS_FRAMING.md`). Report the range and the seed sets, not 3.3 alone.

### 2.2 Marginal economy of processing (Register 4)

Novel viable output added over flow alone, per 1,000 gate evaluations, on seeds 9210–9809 (`REGISTER_4_RESULT.md`):

| Cell | Marginal economy E | Total novel viable per 1,000 evaluations (descriptive) |
|---|---|---|
| C1 canonical | 0.30 | 0.46 |
| C7 open | 1.04 | 1.14 |
| CC complete | 2.61 | 2.65 |

The economy claim is refuted on this measure: canonical is less economical than open (difference −0.738, CI [−0.754, −0.722]) and than complete (−2.308, CI [−2.322, −2.295]). Do not write "per-evaluation efficiency" without naming which measure is meant. This is a measure of gate evaluations only. It is not energy or wall-clock time.

### 2.3 Wiring beyond sparsity (Registers 1, 2, 3)

Degree-preserving shuffle of the canonical wiring (C5 − C1) raises novel viable per event:
- Register 1 topology test (seeds 8330–8389): +0.00068, CI [+0.00034, +0.00102] (sign reversed from the stored difference C1 − C5 = −0.00068).
- Register 2 (seeds 8690–8809): mean +0.00051 (descriptive, no CI in the register).
- Register 3 endpoint (seeds 8810–9209): +0.00054, CI [+0.00041, +0.00068].

Viable per event falls under the shuffle: canonical 0.516–0.517 in each register; shuffled 0.449–0.462 across registers and seed sets. Report this trade-off in the same table as the novelty result.

Out-degree is preserved by the shuffle, so the shuffle result shows that the canonical gap is not explained by out-degree alone. Register 5 (fan-out-only controls) tests whether out-degree alone reproduces the canonical outcome (section 2.7).

### 2.4 The rewiring path (Register 3)

On seeds 8810–9209 (n = 400), five β values from canonical (0) to shuffled (1):
- Primary linear slope of novel viable per event on β: +0.000391 per unit β, CI [+0.000267, +0.000515]. Supported under the registered rule.
- Endpoint replication: +0.000544, CI [+0.000405, +0.000683].
- Descriptive means: β = 0, 0.00403; β = 0.25, 0.00455; β = 0.5, 0.00459; β = 0.75, 0.00444; β = 1, 0.00457.
- At β = 0.25 the realised change is 57% of canonical non-loop edges (46 accepted swaps of 185 possible at β = 1).

Write: "Descriptively, novelty is at its plateau by β = 0.25, on a five-point grid. A transition region lies in (0, 0.25]. The grid does not locate a break point and no discontinuity was tested." Do not write "step function", "ceiling", or "threshold value".

Register 6 (seeds 10210–11009, n = 800) locates the half-rise point at β₅₀ = 0.032, CI [0.019, 0.047], which is SHARP at the registered resolution. Half the rise is complete between β = 0.02 and 0.05; the fraction at β = 0.02 is 0.36. The result does not show a discontinuity. See `REGISTER_6_RESULT.md`.

### 2.5 Open and complete topologies (Registers 1 and 4)

- Open (C7) against canonical: novel viable per event rises from 0.00398 to 0.01549 (Register 4, seeds 9210–9809). Viable per event: 0.516 to 0.523. On Register 1's seeds the open-canonical difference in novelty is +0.0112 with viability roughly flat; quote the register for each figure.
- Complete (CC): novel viable per event 0.0796 with viable per event 0.163 (Register 4). Complete maximises novelty and marginal economy, and it collapses viability.

### 2.6 Topological metrics (Register 2)

Across seeds 8690–8809, the change in modularity, cycles, path length and clustering between the shuffled and canonical topologies does not predict the seed-level change in novelty: ρ = −0.096 for modularity, CI [−0.265, +0.071]. The three secondaries are also null after Holm correction. At the registered power, a true ρ of 0.25 would be detected with probability about 0.79 (corrected from the 0.9 in the registration). Write "no association was detected at the registered power," not "the metrics do not matter."

### 2.8 Single-swap ablation (Register 7)

Sealed in `REGISTER_7_SINGLE_SWAP.md` (`bf192e8a`), analysed in `REGISTER_7_RESULT.md`. Seeds 11010–11409 (n = 400; primary n = 395).

The registered primary, D = Δ1 − ½Δcum on viability (viable per event), is UNRESOLVED: mean +0.0046, 95% CI [−0.0008, +0.0101]. The first accepted swap alone gives about 40% of the β = 0.02 prefix's viability drop (point estimate), which is not enough to support the registered claim that it carries at least half. Each single swap alone lowers viability by a similar amount (−0.014 to −0.020). The claim that a single swap carries the effect must not be made. Novelty single-swap contrasts are descriptive only and uncorrected.

### 2.7 Fan-out-only controls (Register 5)

Sealed in `REGISTER_5_FANOUT.md` (`b5a37491`), analysed in `REGISTER_5_RESULT.md`. Seeds 9810–10209 (n = 400).

- Novelty is reproduced by out-degree within the registered 10% margin: random graphs with the canonical out-degrees give 0.00395 novel viable per event against 0.00405 for canonical (CI includes 0); random graphs with the open out-degrees give 0.01580 against 0.01538 for open.
- Viability is reproduced only within the margin, and not as equality. Random graphs with canonical out-degrees are more viable than canonical (0.551 vs 0.521, CI [+0.020, +0.041]). Random graphs with open out-degrees are less viable than open (0.487 vs 0.521, CI [−0.041, −0.027]). Report both gaps with the margin; do not write 'explained' for viability.
- The shuffle's novelty gain is not reproduced by random targets (shuffled 0.00448 vs random canonical-degree 0.00395). It is associated with in-degree preservation, which Register 5 did not test.

Decision rules, fixed before the run: a comparison counts as "explained by out-degree" only if its 98.75% CI lies inside a margin of 10% of the reference value. Two claims are tested: (1) open outcome explained by open out-degree (RO vs C7, both outcomes); (2) canonical outcome explained by canonical out-degree (RC vs C1, both outcomes). Until the analysis is written and committed, the manuscript may describe the design and the registered rules, and nothing else.

## Act III. Interpretation (labelled, not findings)

*This section reads the results. It does not add to them, and no claim here should be cited as a finding.*

- **The canonical Numogram as a conservative stratum.** Relative to the shuffle, the canonical wiring gives less novelty and more viability (2.3). Relative to random graphs with the same out-degree, it gives less viability (2.7). The conservative reading therefore holds only against the in- and out-degree-preserving shuffle. A reading that the canonical wiring is special for viability is contradicted by the random controls and must not be used.
- **Deterritorialisation.** Rewiring the canonical wiring is read as a deterritorialising move. On the β grid it moves the system into a plateau, with the transition region in (0, 0.25]. The plateau's viability is lower. Keep the reading separate from the measured transition.
- **The Body without Organs.** The complete graph maximises novelty (about 0.080 per event) and minimises viability (0.163). In Deleuze and Guattari's terms it can be read as an un-gated body without organs. This is a reading. The measured content is the novelty and viability numbers in 2.5.
- **Viability and novelty as a frontier.** Across the topologies tested, novelty and viability trade off. Viability is a modelling choice (section Act I), so the frontier is a frontier of this measure.

## Open items before submission

1. Register 5 is analysed (2.7). Viability claims must carry the margin and the CIs, and the conservative-stratum reading is limited accordingly.
2. Register 6 is complete: SHARP at grid resolution, β₅₀ = 0.032, CI [0.019, 0.047] (`REGISTER_6_RESULT.md`). A test of discontinuity inside (0.02, 0.05) would need a finer grid and a registered change-point model. It is not registered and must not be claimed.
2a. Register 7 is complete: UNRESOLVED (§2.8). The first swap does not carry the β = 0.02 viability drop under the registered rule. Do not describe a single swap as the carrier of the effect.
3. A statement of sensitivity to the viability definition and to the processing parameters (the v5 parameter set is pinned, but robustness is untested).
4. Generalisation: the results are for one model. Other substrates are untested.
5. The commit trailer and attribution follow the repository's rules, and the paper should not name a model in its artefacts.
