# Deterritorialising the Diagram
*Sparse routing, desire-flow and the novelty of canonical wiring*

Working draft v0.5. Status: Registers 1–7 analysed. Revision pass (v0.5 adds the exact R2 Holm values, the open-test interval and the located R1 topology data): seed-set separation, per-register figures, R6 and R7 classification wording, implementation and statistics companion documents (`IMPLEMENTATION.md`, `METHODS_STATISTICS.md`, `SEED_SET_FIGURES.md`, `REVIEW_INDEX.md`). Register 7 sealed (`bf192e8a`), completed on seeds 11010–11409 (verdict UNRESOLVED; result in `REGISTER_7_RESULT.md`, commit `4f87773f`). Register 6 sealed (`be30cde4`), completed on seeds 10210–11009; result in `REGISTER_6_RESULT.md`. Empirical sentences follow `PAPER_BLUEPRINT_CORRECTED.md` and the register result documents. Sections marked **[THEORY — interpretation, not a finding]** are a reading of the results and are not supported by the experiments on their own.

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

Viable output falls under the shuffle. Each register is reported on its own seed set. Canonical viable per event is 0.5177 (R1, seeds 8570–8689), 0.5163 (R2, 8690–8809), 0.5169 (R3, 8810–9209), 0.5163 (R4, 9210–9809), 0.5205 (R5, 9810–10209) and 0.5183 (R6, 10210–11009). Shuffled viable per event is 0.4492 (R1), 0.4534 (R2), 0.4620 (R3, β = 1), 0.4612 (R4), 0.4595 (R5) and 0.4558 (R6, β = 1). These values are not averaged across registers. The trade-off is reported in the same table as the novelty result. See `SEED_SET_FIGURES.md`.

### II.4 The rewiring path **[E]** [R3]

On seeds 8810–9209 (n = 400), five values of β move from canonical (0) to shuffled (1).

- Primary linear slope of nvp on β: +0.000391 per unit β, CI [+0.000267, +0.000515]. Supported under the registered rule.
- Endpoint: +0.000544, CI [+0.000405, +0.000683].
- Descriptive means: β = 0, 0.00403; β = 0.25, 0.00455; β = 0.5, 0.00459; β = 0.75, 0.00444; β = 1, 0.00457.
- At β = 0.25, 57% of canonical non-loop edges have changed.

The means are level from β = 0.25 onward, on a five-point grid. A transition region lies in (0, 0.25]. The grid does not locate a break point, and no discontinuity was tested.

### II.5 Open and complete topologies **[E]** [R4]

On seeds 9210–9809 (R4, n = 600), open raises nvp from 0.00398 to 0.01549 (difference +0.01151 per event), with viable per event 0.5163 (canonical) and 0.5227 (open). Complete gives nvp 0.07963 with viable per event 0.1631. Complete maximises novelty and marginal economy, and it collapses viability.

The open-minus-canonical novelty difference is not a single figure across seed sets. On R1 seeds (8570–8689) it is +0.01185; on the open-topology test seeds (8390–8449, n = 60, registered H-open, verdict SUPPORTED) it is +0.01118, 95% paired-by-seed CI [+0.01061, +0.01172] (C7 0.01523 minus C1 0.00405; viable 0.5223 and 0.5232). The viability values 0.518 and 0.527 that appeared in earlier summaries are R1's viable values, not R4's, and are not paired with the +0.0112 difference. Each figure is quoted with its register and seed range.

### II.6 Topological metrics **[E]** [R2]

Across seeds 8690–8809, the change in modularity, cycle count, path length and clustering between shuffled and canonical does not predict the seed-level change in novelty. For modularity, ρ = −0.096, CI [−0.265, +0.071]. The three secondary metrics are also null after Holm correction. The per-metric bootstrap p-values are 0.2718 (modularity Q), 0.3354 (cycles), 0.7863 (clustering) and 0.9965 (path length). Holm step-down across the four metrics gives adjusted values of 1.0000 for all four (raw values multiplied by 4, 3, 2 and 1 respectively, then made monotone). The adjustment method is given in `METHODS_STATISTICS.md` §4. At the registered power, a true ρ of 0.25 would be detected with probability about 0.79. No association was detected at the registered power. This is not evidence that the metrics are irrelevant.

### II.7 Fan-out-only controls **[E]** [R5]

Random graphs matched to canonical out-degree (with self-loops per zone) reproduce canonical novelty within the registered 10% margin: 0.00395 against 0.00405 on R5 seeds 9810–10209 (CI includes zero). Random graphs matched to open out-degree reproduce open novelty within margin: 0.01580 against 0.01538 on the same seeds.

Viability is not reproduced in the same way. On R5 seeds, canonical-degree random graphs are more viable than canonical (0.5511 against 0.5205, CI [+0.020, +0.041]). Open-degree random graphs are less viable than open (0.4865 against 0.5205, CI [−0.041, −0.027]). The margins are taken from R2 reference means (see `METHODS_STATISTICS.md` §5), not from R5's own values. Both viability gaps lie inside the margin, and both CIs exclude zero. Out-degree is therefore sufficient for the novelty within the margin, but not for the viability.

The shuffle's novelty advantage (0.00448) is not reproduced by random targets with canonical out-degrees (0.00395). Register 5 did not test in-degree, so the association of that advantage with in-degree preservation remains a candidate explanation. It is not a result.

### II.8 Break-point test: Register 6 **[E]** [R6]

Register 6 located the half-rise point β₅₀ on the rewiring path. The rule was fixed before the run: SHARP if the 95% CI for β₅₀ ends at or below 0.05; GRADUAL if it starts at or above 0.075; UNRESOLVED otherwise.

On seeds 10210–11009 (n = 800), β₅₀ = 0.032, 95% CI [0.019, 0.047]. The verdict is **SHARP** at the registered resolution: half of the novelty rise is complete between β = 0.02 and β = 0.05, and 96% of it by β = 0.10 (F(0.10) = 0.963). The fraction of the rise at β = 0.02 is 0.36, CI [0.19, 0.54]. Half the rise therefore corresponds to about a third of the realised canonical edge change (about 0.31 of non-loop edges, derived by interpolation between β = 0.02 and 0.05).

The full grid (seeds 10210–11009, n = 800) is:

| β | 0 | 0.02 | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 1 (plateau) |
|---|---|---|---|---|---|---|---|---|
| nvp | 0.00400 | 0.00417 | 0.00434 | 0.00446 | 0.00452 | 0.00449 | 0.00443 | 0.00448 |
| F(β) | 0 | 0.361 | 0.703 | 0.963 | 1.092 | 1.024 | 0.907 | — |
| viable per event | 0.5183 | 0.4722 | 0.4597 | 0.4576 | 0.4586 | 0.4587 | 0.4549 | 0.4558 |

F is non-monotone. It exceeds 1 at β = 0.15 and 0.20 before settling, so the pooled curve overshoots its plateau reference. The estimator uses the first crossing of 0.5 and is not affected by the overshoot. The overshoot is reported, not removed.

The classification is SHARP under the registered rule, and it applies only at the resolution of this grid. The 95% interval for β₅₀ is [0.0186, 0.0469], which lies at or below the registered threshold of 0.05. This establishes that the half-rise location is localized to the interval between the grid points 0.02 and 0.05. It does not establish a mathematical discontinuity. The data are compatible with a steep continuous change inside (0.02, 0.05) as well as with a jump there. Register 6 did not test that distinction.

Viable per event falls from 0.5183 to 0.4722 in the first grid step (β = 0.02) and then stays near 0.46. The viability drop is reported with the novelty result. The R3 five-point grid (β = 0, 0.25, 0.5, 0.75, 1) is retained as a descriptive curve only.

### II.9 First-swap ablation: Register 7 **[E]** [R7]

The β = 0.02 prefix of the rewiring path contains about 3.7 accepted swaps. Register 7 asked whether the first accepted swap, applied alone to the canonical topology, carries at least half of the viability drop that the prefix produces. The rule was fixed before the run. Let D = Δ1 − ½Δcum, where Δ1 is the first swap's viability change and Δcum is the prefix's. SUPPORTED if the 95% CI for D lies wholly below zero; REFUTED (spread) if it lies wholly above zero; UNRESOLVED otherwise.

On seeds 11010–11409 (n = 400; 395 analysable), the verdict is **UNRESOLVED**. D = +0.0046, CI [−0.0008, +0.0101]. The first swap alone lowers viability by 0.0167 (CI [−0.0224, −0.0111]), against a prefix drop of 0.0418 (CI [−0.0493, −0.0345]). The ratio is about 0.40. The point estimate leans toward the spread reading, but the interval includes both readings. The sample does not decide between them.

Of the 400 registered seeds, 395 are analysable. Five are excluded because their first accepted swap falls after attempt 10 and so lies outside the β = 0.02 prefix. S1 is valid on all 400 seeds. The analysability rule (at least 380 seeds) was met.

Descriptively, each single swap applied alone lowers viability by a similar amount: between 0.0137 (k = 6) and 0.0197 (k = 3), on the valid seeds for each k (valid on 68.5% to 100% of seeds). Novelty point estimates for single swaps lie between 0.00011 and 0.00021 per event. The S1–S6 viability and novelty point estimates were not registered, are not corrected for multiplicity, and are not confirmatory. They are not treated as additive: the single swaps were each applied to the canonical topology, not in sequence.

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
7. The first-swap ablation (II.9) is unresolved. The paper does not identify a swap as the carrier of the viability drop. Additivity across swaps, and single-swap effects in sequence, are not tested. The S1–S6 contrasts are unregistered and uncorrected.
8. The break-point result (II.8) is SHARP only at the resolution of the registered grid. It is not a demonstration of a discontinuity.

---

## Methods and reporting

The implementation (parameters, equations, initialisation, graph construction, seeds, software versions and pinned sources) is specified in `IMPLEMENTATION.md`, with exact edge lists in `config/`. The statistical rules, interval construction, multiplicity and equivalence margins are in `METHODS_STATISTICS.md`. Per-register figures on their own seed sets, including the reconciliation of earlier viability and novelty figures, are in `SEED_SET_FIGURES.md`. Per-seed records, preregistrations, analysis scripts and commit hashes are indexed in `REVIEW_INDEX.md`.

Each register's seal is the commit of its registration file, made before any run on its registered seeds. The seal and result commits are listed in the appendix.

## Declarations

- Author and ORCID: **[to be supplied by the author]**
- Affiliation: **[to be supplied by the author]**
- Funding: **[to be supplied by the author]**
- Competing interests: **[to be supplied by the author]**
- Data and code availability: repository https://github.com/adrianjohnsaker-wq/Amelia-0.4 (branch `ccr-83ef0e91-9ph8x3`). Persistent archive DOI: **[not yet minted; to be created at deposit and inserted here]**. Visibility of the repository: **[to be confirmed]**.
- AI-use disclosure: **[wording to be taken from the selected journal's policy once the journal is chosen]**.

## Appendix — registers and sealed commits

Full commit hashes. Each seal is the registration file's commit, made before the registered run. Result commits are the commit of the result document.

| Register | Subject | Seeds | Seal (registration) | Result document (commit) |
|---|---|---|---|---|
| R1 | complete-graph control (H1: CC − C7) | 8570–8689 | `a4e6a9c0b7939f12128e193c4fc82f001f128f97` | `REGISTER_1_RESULT.md` (`f807e5095581508ef030858a492586be8782ff1a`) |
| R1 | topology test (H2: C1 − C5) | 8330–8389 | `136b990f7386a9b3c874798a4b6898046ea9822f` | `TOPOLOGY_TEST_RESULT.md` (`849e74c652c91caa41aafd6650c12b53aefc9c12`) |
| — | open-topology test (H-open: C7 − C1) | 8390–8449 | `97488d49e912c25cb1c8fc676d6c1a424770fac0` | `TOPOLOGY_OPEN_TEST_RESULT.md` (`4a5e559115d488eddf0c5c18698f78050e32e3c8`) |
| R2 | topological mechanism | 8690–8809 | `be2e92b880c861b9c2c920b069a44d69010f962d` (analyser `4fc20b506ffe98e49ed0de4a7950dd9ac990b971`) | `REGISTER_2_RESULT.md` (`c34485cff2941e1ee35f1b287ffa1dc772462bec`) |
| R3 | rewiring sweep | 8810–9209 | `c700bef305f257ebdc28e470fa2c31a42a3333e9` | `REGISTER_3_RESULT.md` (`23852b0260253ef9d4a867fb651fffc6ab02368a`) |
| R4 | cost of processing | 9210–9809 | `ba489191bdc5d7188d8a977416c6b91c8e2d6460` | `REGISTER_4_RESULT.md` (`159566e58ee063878a9c961a05b320b48c684d85`) |
| R5 | fan-out-only controls | 9810–10209 | `b5a374915efa3788b2c5f2a9cfe67a0e81c0c656` | `REGISTER_5_RESULT.md` (`0f6eb0f7a23f22d75d41d76788f6e62fda2ac6a8`) |
| R6 | break-point test | 10210–11009 | `be30cde4c8b1fafd5ccf4c78673f5d5d303694b3` | `REGISTER_6_RESULT.md` (`d748f6608df242f34a96bde016a0c0427a758a1b`) |
| R7 | first-swap ablation | 11010–11409 | `bf192e8ae4b49e8f2a88efb961eb1e710b18fdef` | `REGISTER_7_RESULT.md` (`4f87773f4a583f62f3bf9c1f98850fea683a4192`) |
| — | corrected blueprint | — | `79105b773290f1707d4680fb4f820efaf11aa50a` | `PAPER_BLUEPRINT_CORRECTED.md` |
| — | claims audit | — | `70e1cb1339a09a121cfde31cb209cae6d787d67c` | `FINDINGS_CLAIMS_AUDIT.md` |
