# Deterritorialising the Diagram
*Sparse routing, desire-flow and the novelty of canonical wiring*

Working draft v0.3. Status: Registers 1–7 analysed. Register 7 sealed (`bf192e8a`), completed on seeds 11010–11409 (verdict UNRESOLVED; result in `REGISTER_7_RESULT.md`, commit `4f87773f`). Register 6 sealed (`be30cde4`), completed on seeds 10210–11009; result in `REGISTER_6_RESULT.md`. Empirical sentences follow `PAPER_BLUEPRINT_CORRECTED.md` and the register result documents. Sections marked **[THEORY — interpretation, not a finding]** are a reading of the results and are not supported by the experiments on their own.

Conventions. Register numbers are in brackets, for example [R3]. Sealed commits are listed in the appendix. Figures are per event unless stated. "nvp" is novel viable amalgamations per event; "viable" is viable amalgamations per event.

---

## Prologue — the diagram as a machine of sorting **[THEORY — interpretation, not a finding]**

Every diagram promises an order before anyone has walked it. The Numogram arrives as nine zones and a set of arrows, a small sealed geometry that looks as if it already knows where a flow must go. It is tempting to read such a chart as an engine: wire the zones this way and novelty will follow.

Desire, in the reading this paper takes from Deleuze and Guattari, does not lack an object and wait for one. It is productive: it connects, it couples, it makes machines that run. The question this paper puts to the diagram is therefore not whether it is beautiful or occult, but what it does to a flow that is already producing. Does the diagram make things, or does it sort what is made?

The experiments below give an empirical answer to a narrower question, and the difference matters. They ask what the canonical wiring contributes, measured against an unconstrained flow, against randomised and denser wirings, and against the wiring's own structural controls. The answers are partial and specific to one model. The drama lies in what the answers do not say.

---

## I. The testable question

### I.1 The substrate **[E]**

Desire is modelled as a positive flow with intensity *I* and event probability σ(b₀ + b₁·I) [v5 model]. Each event produces a four-zone amalgamation. Desire endorses a coupling graph, and the amalgamation is drawn from it.

Routing is carried by the Numogram tensor system. `TensorBasedNumogramSystem.transition` draws the next zone with `torch.multinomial` over topology-masked, learned probabilities, and updates those probabilities after each step. The routing is therefore stochastic and learning, not a fixed chart. Each routed edge is also written back as a coupling that desire's walks use.

### I.2 What counts as novelty and viability **[E]**

Novelty is exact-tuple identity on the four-zone sequence. An amalgamation is novel if its tuple has not been produced before in the run.

Viability is defined by the v5 criterion on desire's own coupling graph: each adjacent pair must reach at least the lower median of desire's nonzero coupling weights. Viability is a modelling choice, and every result reports it next to novelty. The frontier described below is a frontier of this measure.

### I.3 The conditions **[E]**

| Cell | Processing | Purpose |
|---|---|---|
| C2 | none (flow alone) | baseline |
| C1 | canonical Numogram (29 gates) | the diagram as given |
| C5 | degree-preserving shuffle of C1 | same out- and in-degree, different wiring |
| C7 | open (canonical plus 21 second-order relation edges) | higher fan-out |
| CC | complete graph (100 edges) | maximal connectivity |
| W-path | rewiring from C1 (β = 0) to C5 (β = 1) | dose path [R3, R6] |
| RC, RO | out-degree-matched random graphs | fan-out-only controls [R5] |
| S1–S6 | single accepted swaps applied alone to C1 | first-swap ablation [R7] |

### I.4 Discipline **[E]**

Each test was registered and sealed (committed) before it was run. Decision rules, sizing and analysers were fixed in advance. Seed ranges were disjoint across registers, and consumed seeds were disclosed. Where a prior observation shaped a later expectation, the registration says so [R4].

---

## II. The registers

### II.1 Flow and processing gain **[E]**

Desire alone is productive: about 65,051 events per 10⁵ steps (flow alone) [CONFIRMATORY_REPORT]. Flow alone yields novel viable output, 0.00137 per event on seeds 9210–9809 [R4].

Processing adds novel viable output over flow by 2.6× to 3.3×, depending on seed set: 3.3 on the confirmatory seeds 8200–8249, 2.6 on 8330–8389, and 3.3 on 8390–8449 [FINDINGS_FRAMING]. The range is reported with its seed sets, not as a single figure.

### II.2 Marginal economy of processing **[E]** [R4]

Measured as novel viable output added over flow alone, per 1,000 gate evaluations, on seeds 9210–9809:

- canonical (C1): 0.30
- open (C7): 1.04
- complete (CC): 2.61

Total novel viable output per 1,000 gate evaluations, which includes the flow's own output, is 0.46, 1.14 and 2.65 for the same cells. The two measures are reported separately. The economy claim is refuted on the marginal measure: canonical is less economical than open (difference −0.738, CI [−0.754, −0.722]) and than complete (−2.308, CI [−2.322, −2.295]). The measure counts gate evaluations only. It is not energy, and it is not wall-clock time.

### II.3 Wiring beyond sparsity **[E]** [R1, R2, R3]

The degree-preserving shuffle of the canonical wiring raises novel viable output per event over the canonical diagram:

- Register 1 topology test: +0.00068, CI [+0.00034, +0.00102];
- Register 2 (mean, no CI registered): +0.00051;
- Register 3 endpoint: +0.00054, CI [+0.00041, +0.00068].

Viable output falls under the shuffle. Canonical viability is 0.516–0.517 in each register, and shuffled viability is 0.449–0.462 across registers and seed sets. The trade-off is reported in the same table as the novelty result.

### II.4 The rewiring path **[E]** [R3]

On seeds 8810–9209 (n = 400), five values of β move from canonical (0) to shuffled (1).

- Primary linear slope of nvp on β: +0.000391 per unit β, CI [+0.000267, +0.000515]. Supported under the registered rule.
- Endpoint: +0.000544, CI [+0.000405, +0.000683].
- Descriptive means: β = 0, 0.00403; β = 0.25, 0.00455; β = 0.5, 0.00459; β = 0.75, 0.00444; β = 1, 0.00457.
- At β = 0.25, 57% of canonical non-loop edges have changed.

The means are level from β = 0.25 onward, on a five-point grid. A transition region lies in (0, 0.25]. The grid does not locate a break point, and no discontinuity was tested.

### II.5 Open and complete topologies **[E]** [R4]

On seeds 9210–9809, open raises nvp from 0.00398 to 0.01549, with viable output 0.516 (canonical) and 0.523 (open). Complete gives nvp 0.0796 with viable output 0.163. Complete maximises novelty and marginal economy, and it collapses viability.

### II.6 Topological metrics **[E]** [R2]

Across seeds 8690–8809, the change in modularity, cycle count, path length and clustering between shuffled and canonical does not predict the seed-level change in novelty. For modularity, ρ = −0.096, CI [−0.265, +0.071]. The three secondary metrics are also null after Holm correction. At the registered power, a true ρ of 0.25 would be detected with probability about 0.79. No association was detected at the registered power. This is not evidence that the metrics are irrelevant.

### II.7 Fan-out-only controls **[E]** [R5]

Random graphs matched to canonical out-degree (with self-loops per zone) reproduce canonical novelty within the registered 10% margin: 0.00395 against 0.00405 (CI includes zero). Random graphs matched to open out-degree reproduce open novelty within margin: 0.01580 against 0.01538.

Viability is not reproduced in the same way. Canonical-degree random graphs are more viable than canonical (0.551 against 0.521, CI [+0.020, +0.041]). Open-degree random graphs are less viable than open (0.487 against 0.521, CI [−0.041, −0.027]). Both viability gaps lie inside the margin, and both CIs exclude zero. Out-degree is therefore sufficient for the novelty within the margin, but not for the viability.

The shuffle's novelty advantage (0.00448) is not reproduced by random targets with canonical out-degrees (0.00395). Register 5 did not test in-degree, so the association of that advantage with in-degree preservation remains a candidate explanation. It is not a result.

### II.8 Break-point test: Register 6 **[E]** [R6]

Register 6 located the half-rise point β₅₀ on the rewiring path. The rule was fixed before the run: SHARP if the 95% CI for β₅₀ ends at or below 0.05; GRADUAL if it starts at or above 0.075; UNRESOLVED otherwise.

On seeds 10210–11009 (n = 800), β₅₀ = 0.032, 95% CI [0.019, 0.047]. The verdict is **SHARP** at the registered resolution: half of the novelty rise is complete between β = 0.02 and β = 0.05, and 96% of it by β = 0.10 (F(0.10) = 0.963). The fraction of the rise at β = 0.02 is 0.36, CI [0.19, 0.54]. Half the rise therefore corresponds to about a third of the realised canonical edge change (about 0.31 of non-loop edges, derived by interpolation between β = 0.02 and 0.05).

The verdict is a location at the grid's resolution. It does not show a discontinuity: at β = 0.02 the rise is partial, and the data are compatible with a steep continuous ramp across (0.02, 0.05) as well as with a jump inside that interval. The CI's upper bound (0.047) lies close to the threshold (0.05). Mean viable per event falls from 0.518 to 0.472 in the first step, to β = 0.02, and then stays near 0.46. The viability drop is reported with the novelty result.

### II.9 First-swap ablation: Register 7 **[E]** [R7]

The β = 0.02 prefix of the rewiring path contains about 3.7 accepted swaps. Register 7 asked whether the first accepted swap, applied alone to the canonical topology, carries at least half of the viability drop that the prefix produces. The rule was fixed before the run. Let D = Δ1 − ½Δcum, where Δ1 is the first swap's viability change and Δcum is the prefix's. SUPPORTED if the 95% CI for D lies wholly below zero; REFUTED (spread) if it lies wholly above zero; UNRESOLVED otherwise.

On seeds 11010–11409 (n = 400; 395 analysable), the verdict is **UNRESOLVED**. D = +0.0046, CI [−0.0008, +0.0101]. The first swap alone lowers viability by 0.0167 (CI [−0.0224, −0.0111]), against a prefix drop of 0.0418 (CI [−0.0493, −0.0345]). The ratio is about 0.40. The point estimate leans toward the spread reading, but the interval includes both readings. The sample does not decide between them.

Descriptively, each single swap applied alone lowers viability by a similar amount: between 0.014 and 0.020 for k = 1 to 6, on the valid seeds for each k (valid on 68.5% to 100% of seeds). Novelty changes from single swaps are small (point estimates below 0.0002 per event). They were not registered as tests, are uncorrected, and are not claimed.

The result does not identify a swap as the carrier of the viability drop. The drop is not confined to the first swap, and additivity across swaps was not tested, because the single swaps were applied to the canonical topology rather than in sequence.

The paper therefore claims a response that is localized, at the resolution of the grid, along the tested rewiring path (II.8), without assigning it to a single initiating edge (II.9). The isolated single-swap profiles remain descriptive.

---

## III. Interlude: the diagram as a compromise **[THEORY — interpretation, not a finding]**

The experiments set up a comparison that the diagram did not choose. On one side stands the canonical wiring, and on the other its own shuffle, its out-degree-matched random twins, the open and complete graphs. Each comparison leaves a different remainder.

Against the shuffle, the canonical diagram gives less novelty and more viability. Read this as the diagram holding a form: it keeps its viable structure at the cost of combinatorial drift. Against random graphs with the same out-degree, the canonical diagram gives the same novelty and less viability. The conservative reading therefore holds only against the shuffle. The diagram is not conservative in any absolute sense.

A compromise formation is one way to name this. The canonical wiring is less novel than the in-degree-preserving rewiring and less viable than the out-degree-preserving randomness. It sits between two pressures that do not meet in it. This is a reading of II.3 and II.7 together. It is not a measurement, and no experiment tested the mechanism behind the compromise.

---

## IV. Act: deterritorialisation along the path **[THEORY — interpretation, not a finding]**

Rewiring the diagram can be read as a deterritorialising move: the codes that bind zones to their exits are loosened, one swap at a time. On the registered path the loosening has a visible effect early. By β = 0.25 the novelty plateau is reached on the five-point grid, and most of the realised edge change has already happened [II.4].

The reading that follows from this is that deterritorialisation is not a gradient to be climbed. It is a change of regime. Register 6 locates the half-rise point between β = 0.02 and β = 0.05 [II.8]. That is sharp at the grid's resolution. It does not decide between a discontinuity and a steep continuous rise, and the paper does not claim to decide it.

Three cautions belong in this section. First, the β axis is the attempt count on the swap stream, not a property of the diagram. A threshold in β is a threshold on this path. Second, a plateau is not a ceiling: the complete graph reaches much higher novelty [II.5], and the diagram's rewirings are not all the ways a diagram can be changed. Third, the viability drop at β = 0.02 is not carried by the first swap alone under the registered rule, and each single swap lowers viability by a similar amount [II.9]. A story in which one swap breaks the form is not supported.

---

## V. The Body without Organs **[THEORY — interpretation, not a finding]**

The complete graph gives the most novelty per event and per gate evaluation, and the lowest viability [II.2, II.5]. In the reading this paper takes from Deleuze and Guattari, a body without organs is a body with every connection open and no fixed organisation. The complete graph can be read as that body. It produces the most, and it holds together the least.

This reading is a way of seeing the numbers, not a result. The measured content is the pair of numbers: novelty per event near 0.080 and viable output near 0.163. Calling this dissolution adds a philosophy. It does not add evidence.

---

## VI. What the experiments do not show

These limits apply to every claim above.

1. One model, one parameter set, and one viability definition. Other substrates are untested.
2. The break-point test (Register 6) locates the half-rise point between β = 0.02 and 0.05 on one nested path per seed. Whether the rise there is a discontinuity or a steep continuous ramp is not tested. Other paths between the topologies are not tested.
3. The random controls keep out-degree and self-loops, not in-degree. The shuffle keeps in-degree. Whether in-degree is the cause of the shuffle's advantage is not tested.
4. Gate evaluations are a proxy for processing work. They are not energy, time or memory. The energy question is open.
5. The metric results (II.6) are null at the registered power. They rule out only associations of about that size or larger.
6. Novelty is the registered outcome. Viability is reported throughout because the trade-off is real, and no result here should be quoted without it.
7. The first-swap ablation (II.9) is unresolved. The paper does not identify a swap as the carrier of the viability drop. Additivity across swaps, and single-swap effects in sequence, are not tested.

---

## Appendix — registers and sealed commits

| Register | Subject | Seeds | Seal | Result document |
|---|---|---|---|---|
| R1 | complete-graph control; topology test | 8570–8689 (and 8330–8389) | 136b990f, a4e6a9c0 | REGISTER_1_RESULT.md, TOPOLOGY_TEST_RESULT.md |
| R2 | topological mechanism | 8690–8809 | be2e92b8 | REGISTER_2_RESULT.md (c34485cf) |
| R3 | rewiring sweep | 8810–9209 | c700bef3 | REGISTER_3_RESULT.md (23852b02) |
| R4 | cost of processing | 9210–9809 | ba489191 | REGISTER_4_RESULT.md (159566e5) |
| R5 | fan-out-only controls | 9810–10209 | b5a37491 | REGISTER_5_RESULT.md (0f6eb0f7) |
| R6 | break-point test | 10210–11009 | be30cde4 | REGISTER_6_RESULT.md (SHARP at grid resolution) |
| R7 | first-swap ablation | 11010–11409 | bf192e8a | REGISTER_7_RESULT.md (UNRESOLVED; result commit 4f87773f) |
| — | corrected blueprint | — | 79105b77 | PAPER_BLUEPRINT_CORRECTED.md |
| — | claims audit | — | 70e1cb13 | FINDINGS_CLAIMS_AUDIT.md |
