# Trading Novelty for Viability: Desiring Production on the Numogram

*Pre-registered experiments on canonical wiring, its controls and a rewiring path, with a reading of connective desire*

Working draft v0.8 for internal review. Status: Registers 1–14 analysed; the two figures are generated from the per-seed data by `make_figures.py`. Empirical sentences follow the result documents and `SEED_SET_FIGURES.md`. Section 6 is marked **[THEORY — each claim marked as tested or as a reading]**: its claims are tested where a register is named and are otherwise readings. Section 7 is marked **[tested; each proposal with its result]**. Register labels: R1a is the complete-graph control (seeds 8570–8689), R1b the topology test (seeds 8330–8389), H-open the open-topology test (seeds 8390–8449), and R2 to R14 the registers of the same numbers (R8–R13 are the programme in `REGISTER_8_13_PROGRAMME.md`, with results in `REGISTER_8_13_RESULT.md`; R14 is in `REGISTER_14_EXTERNAL_STREAM.md`, with results in `REGISTER_14_RESULT.md`).

---

## Abstract

Gilles Deleuze and Félix Guattari describe desire as productive: it couples flows, records them, and does not wait for a lack to be filled. A diagram is a place where such a flow can be tested. We ask what a productive flow does when it is routed through the Numogram, a ten-zone directed diagram with 29 gates that the repository encodes and pins. Desire is modelled as a positive flow that endorses couplings between zones, and the diagram routes that flow through a learning tensor system. Each output is scored on two criteria: novelty (the first appearance of a four-zone tuple in a run) and viability (every adjacent pair is among desire's more strongly endorsed couplings). We report the two together throughout.

Across seven numbered registers (nine sealed registrations, counting the three R1 tests), the canonical wiring is not a novelty maximiser. A degree-preserving shuffle of its gates raises novel viable output by 0.0004 to 0.0006 per event and lowers viable output by 0.055 to 0.069 across six seed sets. Random graphs with the canonical out-degree reproduce canonical novelty within a 10% margin, but their viability is higher than the canonical value by 0.031, and that difference is itself significant. Along a rewiring path from canonical to shuffled wiring, half of the novelty rise is complete between β = 0.02 and β = 0.05. This is a sharp transition at the resolution of the registered grid, and it is not a demonstration of a discontinuity. The first accepted swap on that path does not carry at least half of the viability loss under the registered rule (verdict unresolved). Among the topologies tested, the complete graph gives the most novelty per event and the least viability. Per-event novelty depends on run length, because the complete graph visits about 72% of the tuple space within one run.

Registers 8 to 13 test the broader claims of §3, §6 and §7 on fresh seeds, with decision rules sealed in advance. The connection–viability trade holds across a family of topologies, from sparse to complete. Its cause is not in-degree alone. Each positive-flow feature of desire (intensity feedback and additive endorsement) has a measurable consequence, and removing additive endorsement collapses both novelty and viability. Inclusive recording of routed passages raises novelty and lowers viability. A refrain mechanism is not supported in its registered form, and a residual summary is faithful to the walk without steering it. Per event and per step can give different readings where the event rate changes, and the per-step values are reported beside the registered ones.

The theoretical reading is ours: connective desire appears here as a trade between connection and viability, and the canonical arrangement as a stratum that holds a more viable, less novel form. The three syntheses from *Anti-Oedipus* (disjunctive, conjunctive, and the refrain) are tested in §7. The second disjunctive test needs an external input the model lacks; once that input was added (Register 14), routing did not follow the stream's distribution across zones.

---

## 1. Introduction

A diagram promises an order before anyone has walked it. The Numogram arrives as ten zones and a set of arrows, a small closed geometry that appears to know where a flow must go. It is tempting to treat such a chart as an engine: wire the zones this way, and novelty will follow. This paper does not take that temptation. It treats the diagram as a machine of sorting, and asks what it does to a flow that is already productive.

Deleuze and Guattari (1983) describe desire as productive. It does not lack an object and wait for one. It connects, records and consumes flows, and it works through three syntheses: connective (flows coupled and cut), disjunctive (flows recorded under alternatives) and conjunctive (a subject formed as their residue). The present study does not test the three syntheses. It tests a narrower question that the first synthesis raises: what does routing a productive flow through a fixed diagram add to the flow alone, and how much of that addition depends on the diagram's particular arrangement rather than on its degree structure?

Three questions organise the results.

- **Q1.** Does processing by the Numogram add novel viable output over the flow alone? (Section 5.1.)
- **Q2.** Does the canonical arrangement contribute beyond its degree sequence? The shuffle and the degree-matched random controls answer this. (Sections 5.2, 5.5, 5.6 and 5.14.)
- **Q3.** Is there a point on a path from canonical to shuffled wiring where the response changes, and does one swap carry the response? (Sections 5.3 and 5.7.)
- **Q4.** Do the positive features of desire, intensity feedback and additive endorsement, change the outcomes? (Sections 5.9 and 5.15.)
- **Q5.** Does the connection–viability trade hold across topologies, and is it due to in-degree? (Sections 5.10 and 5.14.)
- **Q6.** Do the three syntheses' proposals (inclusive recording, refrain, residual subject) change the outcomes? (Sections 5.11 to 5.13.)

Every test was registered and sealed before it was run, with decision rules and sizing fixed in advance. Each registration and its result document are indexed in the appendix and in `REVIEW_INDEX.md`. The paper does not claim that the Numogram is what Deleuze and Guattari had in mind, that the findings transfer to other substrates, or that viability is the only sensible criterion. Viability is a modelling choice, and every result is reported next to it.

---

## 2. The Numogram as encoded

### 2.1 Zones and currents

The repository encodes the Numogram as ten zones, indexed 0 to 9. Each zone carries a name, a current (one of Abyss, Plex, Lemur and Barker in the encoding) and a syzygy partner. The partner of zone *z* is zone 9 − *z*, so the zones pair as 0–9, 1–8, 2–7, 3–6 and 4–5. Table 1 gives the encoding exactly as it appears in `FullNumogram.py`.

**Table 1.** Zones of the pinned Numogram encoding.

| Zone | Name in encoding | Current | Syzygy partner |
|---|---|---|---|
| 0 | Pandemonium / Barker Index | Abyss | 9 |
| 1 | Plex / Origin Surge | Plex | 8 |
| 2 | Lemur / Cryptic Weft | Lemur | 7 |
| 3 | Barker / Surge Channel | Barker | 6 |
| 4 | Mid-Decad Anchor | Plex | 5 |
| 5 | Hyper-Grounded Flux | Lemur | 4 |
| 6 | Barker / Return Spine | Barker | 3 |
| 7 | Lemur / Phase Threshold | Lemur | 2 |
| 8 | Plex / Vortex Terminal | Plex | 1 |
| 9 | Pandemonium / Terminal Horizon | Abyss | 0 |

The names and currents in Table 1 are those of the pinned source's `INITIAL_ZONES` encoding, and they are not a published reference. The same source contains a second encoding, `CCRU_ZONES`, which uses different current names (Plex, Time-Circuit, Warp) and assigns zones differently. The two cannot both be right, and this paper uses only the first. Register 10 depends on the currents, so its result holds for that encoding only. The primary source for the zone names and currents should be cited by the authors before submission (see Declarations).

### 2.2 Gates

The canonical diagram has 29 directed gates. The source gives 11 original gates, which the repository's commentary describes as preserving the original graph, and it adds the missing syzygy, current and digital-cumulation gates. Four of the 29 gates are self-loops, at zones 0, 1, 3 and 9. The original gates include, for example, the gate 0 → 9, which joins the two Pandemonium zones.

### 2.3 Conditions

Table 2 gives every topology used. The notation C, W, R, S and CC matches the registrations.

**Table 2.** Topologies and processing conditions.

| Cell | Processing | Edges | Self-loops | Construction |
|---|---|---|---|---|
| C2 | none (flow alone) | 0 | 0 | desire without routing |
| C1 | canonical Numogram | 29 | 4 | the diagram as encoded |
| C5 | shuffled | 29 | 4 | degree-preserving double-edge swap of the 25 non-loop gates |
| C6 | random | 29 | varies | 29 uniformly placed cells, weights uniform on (0, 1) |
| C7 | open | 50 | 4 | canonical plus 21 edges that arise as second-order compositions of the syzygy, current and gate maps, weight 0.0 |
| CC | complete | 100 | 10 | all ordered pairs; canonical weights where defined, otherwise 0.0 |
| RC, RO | degree-matched random | as reference | as reference | out-degree of C1 (RC) or C7 (RO), loops kept per zone, targets uniform |
| W / B path | rewiring, β ∈ [0, 1] | 29 | 4 | β sets the number of swap attempts round(β · 20 · 25); β = 0 is canonical and β = 1 the shuffle |
| S1–S6 | single swap *k* alone | 29 | 4 | the *k*th accepted swap of the path, applied to canonical targets |

Table 2 has no interpretive content. The construction of each cell is in `IMPLEMENTATION.md` §6, and the exact edge lists are in `config/`.

---

## 3. Desire as a positive flow

### 3.0 Position

The paper takes desire in Deleuze and Guattari's sense as productive: it couples, records and connects flows, and it does not wait for a lack to be filled (*Anti-Oedipus*; *A Thousand Plateaus*, including the account of the three syntheses). The model implements three commitments. Each is a feature that Register 8 removes or reverses in turn, so that its contribution can be measured rather than assumed.

1. **Intensity feeds the flow.** The event rate rises with intensity (b₁ > 0). A flow that is already running produces more events.
2. **Endorsement is additive.** Desire strengthens what it has already connected (W_d += 1, with the endorsed pair drawn in proportion to W_t + ε). Nothing in the rule rewards absence or need.
3. **There is no lack term.** The model has no target, deficit or unmet quantity toward which events are drawn.

The paper does not claim the following. It does not claim that the model is Deleuze and Guattari's theory of desire, nor that it shows desire to be positive in any ontological sense. It does not claim that a lack-based desire would perform worse: Register 8 measures what changes when each commitment is altered, and reports the result whatever it is. And it does not treat viability as neutral. Viability is defined on desire's own endorsements, which makes the connection–viability trade (§6) partly a consequence of that choice. A different viability measure would move the trade, and the paper reports it with that qualification throughout.

### 3.1 Events and intensity

At each step of a run of T = 20 000 steps, an event occurs with probability σ(b₀ + b₁·I), where σ(x) = 1 / (1 + e^(−x)), b₀ = −1.0, b₁ = 0.1, and I is an intensity. Intensity decays by a factor (1 − λ) each step, with λ = 0.02, and increases by γ = 0.5 at each event. Intensity is therefore a record of recent activity, and it does not depend on any output or on the diagram. Events, and therefore event times, are the same across processing conditions for a given seed.

### 3.2 Amalgamations and endorsement

An event produces a four-zone amalgamation. The first zone is drawn uniformly. Each next zone is drawn with probability proportional to W_t[s][j] + ε over all zones j, where W_t = W_d + W_p, ε = 0.05, and W_d and W_p are the desire and processing coupling matrices. Desire then endorses one ordered pair (a, b), drawn with probability proportional to W_t[a][b] + ε over all 100 cells, and sets W_d[a][b] ← W_d[a][b] + 1. Desire therefore strengthens what it has already made connections through. No term rewards absence or need.

### 3.3 Processing

Processing replaces the raw walk with a Numogram walk when a processing condition is active. The Numogram's tensor system chooses each next zone from topology-masked scores, combining a learned transition tensor, a learned zone-magnetism term and a fixed per-zone term. It draws the zone with a seeded multinomial sample, and it then updates the tensor and the magnetism on the edge it traversed, with a learning rate of 0.01. Each routed edge a → b also increments the processing coupling W_p[a][b] by κ = 1, which desire's later walks use. Processing never writes W_d, so processing can make an output viable only by routing it through couplings that desire has endorsed.

### 3.4 Novelty, viability and cost

An output is **novel** if its four-zone tuple has not occurred earlier in the run. An output is **viable** if each of its three adjacent pairs (a, b) has W_d[a][b] ≥ θ, where θ is the lower median of the positive entries of W_d at production time. Novelty and viability are counted per run and reported per event. The main outcome is **novel viable output per event** (nvp), and the trade-off is reported as **viable output per event**.

Processing cost is counted in gate evaluations. At each routed step, the number of evaluations is the out-degree of the current zone in the topology mask, and a run has three routed steps per event. Cost per event is gate evaluations divided by events.

### 3.5 Why the two criteria pull apart

Viability is defined on desire's own couplings, W_d, and processing feeds W_p, which desire's walks use. So the diagram can increase novelty by sending the walk to zones that were not previously visited together, and viability falls when those new pairs were not endorsed. The trade-off is therefore not an accident of measurement. It follows from the definitions, and the study is designed to show its size and to test what drives it.

---

## 4. Design and statistics (summary)

Each register fixes its seeds, cells, outcome, decision rule and analysis before it is run. The seed ranges are disjoint across registers, and the consumed ranges are listed in `REVIEW_INDEX.md`. Intervals are percentile bootstraps over seeds (10 000 resamples, `random.Random(12345)`). The seed is the inferential unit, and comparisons are paired by seed. Confidence levels follow each register's multiplicity rule, which is 95% for single primaries, 97.5% for two tests, and 98.75% for the four comparisons of R5. Equivalence in R5 uses margins of 10% of a reference value fixed from R2. The full rules and every registered statistic are in `METHODS_STATISTICS.md`, and the implementation in `IMPLEMENTATION.md`.

Registers 8 to 13 test the broader claims of §3, §6 and §7 (`REGISTER_8_13_PROGRAMME.md`, sealed at `255d3cc5`, fresh seeds 11410–13109). Each claim is turned into a measured contrast with its decision rule fixed in advance. They use a variant module, `flow12.py`, which reproduces the v5 model exactly in its default configuration (checked on a consumed seed before sealing). Register 8 removes or reverses each positive-flow feature (intensity feedback, additive endorsement). Register 9 measures the connection–viability trade over a density family of topologies. Register 10 compares inclusive, single-label and no recording, holding the total recorded mass constant. Register 11 adds a refrain mechanism with and without a ceiling. Register 12 tests whether a residual summary is faithful to the walk, and checks that it does not change the output. Register 13 compares an in-degree-only control with the degree-preserving shuffle. The second §7 test, which reads the record back at exits from an external stream, is registered as Register 14 (`REGISTER_14_EXTERNAL_STREAM.md`, sealed at `4c4c0e67`, fresh seeds 13110–13409). It adds an input the model did not have, and it is reported in §5.16.

Descriptive intervals in this paper use the same bootstrap convention and are labelled as descriptive. They are not registered tests.

---

## 5. Results

Table 3 summarises every registered verdict and the main descriptive estimates. The subsections give the detail.

**Table 3.** Registered verdicts and principal estimates. Intervals are 95% unless stated.

| Register | Question | Seeds (n) | Estimate [interval] | Verdict |
|---|---|---|---|---|
| R1a | complete graph vs open, novelty (H1: CC − C7) | 8570–8689 (120) | +0.06369 [+0.06290, +0.06450] | supported |
| H-open | open vs canonical, novelty | 8390–8449 (60) | +0.01118 [+0.01061, +0.01172] | supported |
| R1b | canonical vs shuffle, novelty (H2: C1 − C5) | 8330–8389 (60) | −0.00068 [−0.00102, −0.00034] | reversed (shuffle higher) |
| R2 | modularity vs shuffle novelty gain (Spearman ρ) | 8690–8809 (120) | ρ = −0.096 [−0.265, +0.071] | not supported; Holm p = 1.0000 for all four metrics |
| R3 | slope of nvp on β, rewiring path | 8810–9209 (400) | +0.000391 per unit β [+0.000267, +0.000515] | supported |
| R4 | marginal economy, canonical vs open (per 1 000 gate evaluations) | 9210–9809 (600) | −0.738 [−0.754, −0.722] | refuted |
| R5 | novelty of canonical reproduced by out-degree (B1), 10% margin | 9810–10209 (400) | −0.00010 [−0.00026, +0.00006] | within margin (98.75%) |
| R5 | novelty of open reproduced by out-degree (A1), 10% margin | 9810–10209 (400) | +0.00042 [+0.00003, +0.00082] | within margin (98.75%) |
| R5 | viability of canonical reproduced by out-degree (B2), 10% margin | 9810–10209 (400) | +0.03052 [+0.02000, +0.04104] | within margin (98.75%); gap significant |
| R5 | viability of open reproduced by out-degree (A2), 10% margin | 9810–10209 (400) | −0.03402 [−0.04127, −0.02668] | within margin (98.75%); gap significant |
| R6 | half-rise point β₅₀, rewiring path | 10210–11009 (800) | 0.0322 [0.0186, 0.0469] | SHARP at grid resolution |
| R7 | first swap carries ≥ half the β = 0.02 viability loss (D) | 11010–11409 (395 analysable of 400) | +0.0046 [−0.0008, +0.0101] | unresolved |
| R8 | six contrasts vs canonical: intensity feedback and endorsement, novelty and viability | 11410–11609 (200) | all six DIFFER (e.g. L − D+ viability −0.52070 [−0.53011, −0.51151]) | DIFFER (99.17%) |
| R9 | slope of novelty on density | 11610–11909 (300) | +0.10187 [+0.10128, +0.10246] | SUPPORTED (97.5%) |
| R9 | slope of viability on density | 11610–11909 (300) | −0.66516 [−0.67947, −0.65116] | SUPPORTED (97.5%) |
| R10 | single vs none, novelty and viability | 11910–12209 (300) | +0.00400 and +0.50579 | DIFFER (98.75%) |
| R10 | inclusive vs single, novelty and viability | 11910–12209 (300) | +0.00044 [+0.00023, +0.00065]; −0.02173 [−0.02950, −0.01403] | DIFFER (98.75%) |
| R11 | capped vs no pull, return rate | 12210–12509 (300) | −0.00011 [−0.00014, −0.00008] | NOT SUPPORTED (97.5%) |
| R11 | uncapped vs capped, saturation | 12210–12509 (300) | +0.00475 [+0.00461, +0.00489] | SUPPORTED (97.5%) |
| R12 | identity; faithfulness | 12510–12809 (300) | 0 mismatches; r = 0.99468 [0.99461, 0.99476] | FAITHFUL (95%) |
| R13 | RI − C1 and C5 − RI, novelty | 12810–13109 (300) | −0.00037 [−0.00057, −0.00017]; +0.00073 [+0.00054, +0.00092] | BEYOND IN-DEGREE (97.5%) |
| R14 | readback: mean Spearman ρ, stream outflow against routed outflow across 10 zones | 13110–13409 (300) | −0.00647 [−0.04441, +0.03239] | NOT SUPPORTED (95%) |

### 5.1 Processing adds novelty over the flow alone (Q1)

Processing raises novel viable output above the flow alone in every register. It does not raise novelty as such: flow alone produces more novel tuples per event (0.039 against 0.022 on R4 seeds, §5.8). Processing adds novel viable output because most of the flow's extra novel tuples are not viable. The ratio of canonical to flow-alone nvp is 2.9 on R1a seeds (0.00397 against 0.00139), 2.6 on R2 seeds (0.00394 against 0.00152), 2.9 on R4 seeds (0.00398 against 0.00137), 3.3 on the confirmatory seeds 8200–8249 (0.00400 against 0.00121) and 3.3 on H-open seeds (0.00405 against 0.00123). The range is reported with its seed sets, and it is not a single figure.

The cost of that addition is measured in gate evaluations (R4, seeds 9210–9809). Per 1 000 gate evaluations, the marginal novel viable output added over the flow alone is 0.30 for the canonical diagram, 1.04 for the open topology and 2.61 for the complete graph. The canonical diagram is therefore less economical on this measure than the open topology, with a difference of −0.738 (CI [−0.754, −0.722]), and than the complete graph, with a difference of −2.308 (CI [−2.322, −2.295]). The measure counts gate evaluations only. It is not energy or time.

### 5.2 The shuffle raises novelty and lowers viability (Q2)

Table 4 gives the canonical-to-shuffle contrast in each register, on its own seeds. Novelty is the outcome of the register, and viability is the trade-off that every register reports.

**Table 4.** Shuffled minus canonical, on each register's seeds.

| Register | Seeds (n) | Δ nvp | Δ viable per event [95%] | Status of the novelty contrast |
|---|---|---|---|---|
| R1a | 8570–8689 (120) | +0.00055 (0.00452 − 0.00397) | −0.0685 [−0.0838, −0.0529] | descriptive |
| R2 | 8690–8809 (120) | +0.00051 [+0.00025, +0.00078] | −0.0629 [−0.0795, −0.0456] | descriptive (no registered interval) |
| R3 | 8810–9209 (400) | +0.00054 [+0.00041, +0.00068] (endpoint) | −0.0549 [−0.0626, −0.0471] | registered endpoint |
| R4 | 9210–9809 (600) | +0.00064 (0.00462 − 0.00398) | −0.0551 [−0.0616, −0.0484] | descriptive |
| R5 | 9810–10209 (400) | +0.00043 (0.00448 − 0.00405) | −0.0610 [−0.0692, −0.0529] | descriptive |
| R6 | 10210–11009 (800) | +0.00048 (0.00448 − 0.00400) | −0.0625 [−0.0683, −0.0568] | descriptive |

R1b, the topology test on seeds 8330–8389 (n = 60), was registered as H2 with the prediction that canonical would give more novelty than the shuffle. The registered verdict was reversed: C1 − C5 = −0.00068 [−0.00102, −0.00034], so the shuffle gives more novelty. The processing effect in the same seeds replicated (C1 − C2 = +0.00233).

Across the six seed sets, the shuffle raises novel viable output by about 0.0004 to 0.0006 per event, which is about 10% to 15% of the canonical value. It lowers viable output by 0.055 to 0.069, which is about 11% to 13% of the canonical value of roughly 0.52. The novelty gain is small in absolute terms and consistent in sign. The viability loss is larger and more consistent in size. Figure 1 shows these contrasts with their intervals.

![Figure 1. Viability contrasts by register. Shuffle minus canonical (grey) and the two out-degree random controls (red) against their references, paired by seed, with descriptive 95% bootstrap intervals. Generated by make_figures.py from the per-seed files.](figures/fig1_viability_contrasts.png)

### 5.3 The rewiring path: a sharp rise at grid resolution (Q3)

The rewiring path moves from the canonical topology (β = 0) to the shuffle (β = 1) by a fixed number of degree-preserving swaps. The nominal β sets the number of swap attempts. The realised change is a prefix of an accepted-swap stream and does not move linearly with β.

**Coarse grid (R3, seeds 8810–9209, n = 400).** On the five-point grid β = 0, 0.25, 0.5, 0.75 and 1, the pooled nvp means are 0.00403, 0.00455, 0.00459, 0.00444 and 0.00457. The registered primary, the per-seed slope of nvp on β, is positive: +0.000391 per unit β, CI [+0.000267, +0.000515]. The endpoint replicates: +0.00054 [+0.00041, +0.00068]. The five-point curve is level from β = 0.25 onward. The coarse grid cannot locate a break, and it is reported here as descriptive.

**Registered grid (R6, seeds 10210–11009, n = 800).** The half-rise point β₅₀ is the first grid crossing of F ≥ 0.5, where F(β) = (m_β − m₀) / (m₁ − m₀) for pooled nvp means m, with linear interpolation. The grid is β ∈ {0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25}, and β = 1 is the plateau reference. Table 5 gives the full grid.

**Table 5.** R6 grid on seeds 10210–11009 (n = 800).

| β | 0 | 0.02 | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 1 (plateau) |
|----------------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|
| nvp | 0.00400 | 0.00417 | 0.00434 | 0.00446 | 0.00452 | 0.00449 | 0.00443 | 0.00448 |
| F(β) | 0 | 0.361 | 0.703 | 0.963 | 1.092 | 1.024 | 0.907 | — |
| viable per event | 0.5183 | 0.4722 | 0.4597 | 0.4576 | 0.4586 | 0.4587 | 0.4549 | 0.4558 |
| accepted swaps (mean) | 0 | 3.7 | 9.2 | 18.4 | 27.6 | 36.9 | 46.1 | — |
| canonical non-loop edges changed (mean) | 0 | 0.235 | 0.423 | 0.534 | 0.565 | 0.579 | 0.577 | — |

The estimate is β₅₀ = 0.0322, with a 95% bootstrap interval of [0.0186, 0.0469]. The registered rule classifies a result as SHARP if the interval's upper bound is at or below 0.05, GRADUAL if its lower bound is at or above 0.075, and UNRESOLVED otherwise. The result is **SHARP** at the resolution of this grid. Half the novelty rise is complete between β = 0.02 and β = 0.05, and 96% of it by β = 0.10. Figure 2 shows the curve and the interval.

Three qualifications apply.

1. **The result localises the transition at grid resolution.** It does not establish a mathematical discontinuity. At β = 0.02 the rise is partial (F = 0.361, CI [0.186, 0.537]). The data are compatible with a steep continuous change across (0.02, 0.05), and also with a jump there. Register 6 did not test that distinction, and the paper does not claim it.
2. **The curve overshoots.** F exceeds 1 at β = 0.15 (1.092) and β = 0.20 (1.024) before settling back to 0.907 at β = 0.25. The estimator uses the first crossing of 0.5 and is unaffected by the overshoot. The overshoot is reported, not removed.
3. **The β axis is the attempt budget, not a property of the diagram.** The realised change at β = 0.02 is 0.235 of the non-loop canonical edges, and the change at β = 0.05 is 0.423. A break in β is a break on this path, and it must be read with the realised change alongside it.

The viability drop is almost entirely in the first grid step: viable output falls from 0.5183 to 0.4722 at β = 0.02, and then stays between 0.455 and 0.460 for every larger value of β up to 0.25 (the β = 1 plateau reads 0.456).

![Figure 2. R6 rise fraction F(β) on the registered grid, seeds 10210–11009 (n = 800). The shaded band is the 95% bootstrap interval for β₅₀; the dashed line marks F = 0.5. Generated by make_figures.py.](figures/fig2_r6_rise.png)

### 5.4 Open and complete topologies

Opening the gates raises novelty. Under the registered open-topology test (H-open, seeds 8390–8449, n = 60), C7 − C1 = +0.01118 [+0.01061, +0.01172], and the verdict was supported. On the R4 seeds, nvp rises from 0.00398 to 0.01549 (a difference of +0.01151 per event), and viable output moves from 0.5163 to 0.5227. The earlier figure of +0.0112 comes from H-open, and the earlier viability pair of 0.518 and 0.527 comes from R1a. They are not from the same seed set and are not presented together.

The complete graph gives the most novelty per event of any topology tested: 0.07963 on R4 seeds, against 0.01549 for the open topology. Its viable output is 0.1631, so it collapses viability. The registered primary of R1a, the difference CC − C7, is +0.06369 [+0.06290, +0.06450]. On the same measure the complete graph beats the open topology, and on viability the order is reversed. Among the topologies tested, the complete graph is the most novel and the least viable, and that is the extent of the claim.

### 5.5 Topological metrics (R2)

The primary of R2 is the Spearman correlation across seeds between the change in modularity Q and the change in nvp under the shuffle: ρ = −0.096, with a 95% interval of [−0.265, +0.071]. The primary was not supported. Three secondary metrics, cycles, path length and clustering, were tested with a Holm step-down across the four metrics. The per-metric bootstrap p-values are 0.2718 (Q), 0.3354 (cycles), 0.7863 (clustering) and 0.9965 (path length). Holm's adjustment, which multiplies the sorted values by 4, 3, 2 and 1 and then takes a running maximum, gives 1.0000 for all four. No secondary is supported. The procedure is set out in `METHODS_STATISTICS.md` §4.

At the registered power, a true correlation of 0.25 would have been detected with probability of about 0.79. No association was detected at that power. This is not evidence that the metrics are irrelevant.

### 5.6 Out-degree controls (R5)

Random graphs with the out-degree of a reference (canonical or open), self-loops kept per zone and targets uniform, were compared with that reference on R5 seeds. The registration fixed margins at 10% of reference values taken from R2. A comparison is WITHIN its margin if its 98.75% interval lies inside the margin, and DIFFERS if the interval excludes zero and lies outside the margin. Table 3 gives the four verdicts, and Table 6 restates them with the reference values.

**Table 6.** R5 out-degree controls, seeds 9810–10209 (n = 400). Margins are fixed from R2 references.

| Comparison | Mean difference | 98.75% interval | Margin | Verdict |
|---|---|---|---|---|
| nvp(RO) − nvp(C7) | +0.00042 | [+0.00003, +0.00082] | ±0.00155 | within |
| viable(RO) − viable(C7) | −0.03402 | [−0.04127, −0.02668] | ±0.0520 | within; gap significant |
| nvp(RC) − nvp(C1) | −0.00010 | [−0.00026, +0.00006] | ±0.00039 | within |
| viable(RC) − viable(C1) | +0.03052 | [+0.02000, +0.04104] | ±0.0516 | within; gap significant |

Mean viability on R5 seeds is 0.5205 for C1 (0.52054), 0.5205 for C7 (0.52048), 0.4865 for RO and 0.5511 for RC. C1 and C7 agree to four decimals by coincidence: their per-seed values differ on all 400 seeds, and their novelty differs (0.00405 against 0.01538). The margins do not use these R5 values. They are fixed from register 2 (seeds 8690–8809), where the reference viabilities are 0.5163 for C1 and 0.5195 for C7.

**What the verdicts say.** Out-degree with self-loops reproduces novelty within the margin, and the canonical novelty CI is centred on zero. For viability, the verdicts are also WITHIN, but both viability gaps are significant: random graphs with canonical out-degree are more viable than the canonical diagram by 0.031, and random graphs with open out-degree are less viable than the open topology by 0.034. The margin for viability is wide, 0.052, and a gap of 0.03 lies inside it. The R5 result document states that a narrower margin would have returned DIFFERS for both viability comparisons. Out-degree therefore explains the novelty within the margin, and it explains the viability only within a wide margin. The earlier wording "sufficient for the novelty but not for the viability" conflated these two readings and is withdrawn.

**Shuffle novelty.** The shuffle's novelty gain (C5 nvp 0.00448, against canonical 0.00405 on R5 seeds, a difference of +0.00043) is not reproduced by random targets with the canonical out-degree (RC nvp 0.00395). The shuffle preserves in-degree, and the random controls do not. The association with in-degree is a candidate explanation that R5 did not test, and it is not a result.

### 5.7 The first swap on the path (R7)

R7 asked whether the first accepted swap of the rewiring stream, applied alone to the canonical targets, carries at least half of the viability loss of the β = 0.02 prefix. The paired contrast is D = Δ1 − ½Δcum, where Δ1 = v(S1) − v(C1) and Δcum = v(B02) − v(C1), with v the viable output per event.

On seeds 11010–11409 (n = 400), 395 seeds are analysable. Five are excluded because the first accepted swap falls after attempt 10, outside the β = 0.02 prefix. S1 is valid on all 400 seeds. The registered rule requires at least 380 analysable seeds, which was met. The mean of D is +0.0046, with a 95% interval of [−0.0008, +0.0101]. The rule gives SUPPORTED if the interval lies wholly below zero and REFUTED (spread) if it lies wholly above zero. The verdict is **UNRESOLVED**.

The components are Δ1 = −0.0167 [−0.0224, −0.0111] (n = 400) and Δcum = −0.0418 [−0.0493, −0.0345] (n = 400). The ratio of the means is about 0.40. The point estimate leans toward the spread reading, but the interval includes both readings, and this sample does not decide between them.

The single-swap profile is descriptive. Applied alone, each swap k = 1 to 6 lowers viable output by between 0.0137 (k = 6) and 0.0197 (k = 3), on the seeds where that swap is valid. Validity falls with k: 400, 352, 321, 294, 274 and 279 valid seeds of 400. Novelty point estimates lie between 0.00011 and 0.00021 per event. These six profiles were not registered as tests, are not corrected for multiplicity, and are not confirmatory. They are not additive, because each swap was applied to the canonical topology and not in sequence. The result does not identify any swap as the carrier of the viability loss.

### 5.8 Run length and saturation

Each run has about 12 960 to 12 980 events, out of T = 20 000 steps, and the event rate is the same across conditions. Novelty counts first appearances of four-zone tuples, so the number of novel outputs in a run equals the number of distinct tuples it visits. The tuple space has 10 000 members.

| Cell (R4 seeds) | Distinct tuples per run | Share of 10⁴ tuple space | Novel per event |
|---|---|---|---|
| C1 canonical | 288 | 2.9% | 0.022 |
| C5 shuffled | 280 | 2.8% | 0.022 |
| C2 flow alone | 503 | 5.0% | 0.039 |
| C7 open | 1 337 | 13.4% | 0.103 |
| CC complete | 7 210 | 72.1% | 0.556 |

On R5 seeds the random controls visit 234 tuples (RC) and 1 168 (RO) per run. The canonical topology visits a small part of the space, and the complete graph visits most of it. The per-event rate for the complete graph is therefore a rate over a space that is filling during the run. At T = 20 000 it will decline as the space fills, and a longer run would give a lower rate. The comparisons in this paper hold T fixed across all cells, so they are valid at that length. They are not run-length-free properties, and a rate for the complete graph should not be quoted without its run length. The dependence on T was not tested, and a registered run-length study is a design task for the future.

### 5.9 Positive-flow features (R8)

Register 8 removes or reverses each positive-flow feature in turn, keeping the rest of the model fixed (§3.0). Table 7 gives the arms. Six contrasts against the canonical model are registered, each at the Bonferroni level for six tests (99.17%).

**Table 7.** R8 arms (seeds 11410–11609, n = 200) and contrasts against D+.

| Arm | Change | Novel viable per event | Viable per event | Events per 1 000 steps |
|---|---|---|---|---|
| D+ | canonical | 0.00402 | 0.52081 | 648 |
| D0 | b₁ = 0 (no intensity feedback) | 0.00992 | 0.50138 | 269 |
| Dm | b₁ = −0.1 (intensity suppresses events) | 0.01405 | 0.49297 | 188 |
| L | endorsement ∝ 1/(W_t + ε) | 0.00007 | 0.00010 | 648 |

All six contrasts DIFFER. D0 − D+ is +0.00590 for novelty [+0.00542, +0.00640] and −0.01942 for viability [−0.03128, −0.00825]. Dm − D+ is +0.01002 for novelty [+0.00933, +0.01073] and −0.02784 for viability [−0.03902, −0.01618]. L − D+ is −0.00396 for novelty [−0.00416, −0.00376] and −0.52070 for viability [−0.53011, −0.51151].

Removing additive endorsement collapses both novelty and viability. Endorsement that favours unconnected pairs spreads desire's coupling thinly, so almost no output has every pair above the viability threshold. That collapse is partly definitional, because viability is defined on desire's own endorsements (§3.4).

The per-event novelty of D0 and Dm is higher than that of D+, but their event rates are two to three and a half times lower. Per step, their novelty is not higher (§5.15). Per-event contrasts across arms with different event rates must be read with the per-step values.

### 5.10 The trade across a density family (R9)

Register 9 builds topologies with 20, 40, 60, 80 and 100 directed cells on the 10 × 10 grid, with uniform weights and at least one outgoing cell per zone. The slope of each seed's outcome across the five densities is the unit of test (n = 300).

**Table 8.** R9 density family, seeds 11610–11909 (n = 300).

| Density | Novel viable per event | Viable per event |
|---|---|---|
| 0.2 | 0.00127 | 0.72493 |
| 0.4 | 0.00971 | 0.40860 |
| 0.6 | 0.02865 | 0.28183 |
| 0.8 | 0.05570 | 0.20557 |
| 1.0 | 0.08014 | 0.16129 |

The slope of novelty on density is +0.10187 per unit density, with a 97.5% interval of [+0.10128, +0.10246]. The slope of viability is −0.66516, with a 97.5% interval of [−0.67947, −0.65116]. Both are SUPPORTED. The trade is therefore present across the family, not only between the canonical arrangement and its neighbours. The density-1.0 arm, the complete grid with uniform weights, reproduces the complete-graph figures of §5.8 (0.080 novel viable per event, 0.16 viable).

Events are the same across densities (about 648 per 1 000 steps), so these per-event slopes are not confounded by event rate. Density also changes in-degree and out-degree together, so R9 does not show whether the trade is due to in-degree. §5.14 tests a different contrast.

### 5.11 Recording (R10)

Register 10 compares three ways of recording routed passages in desire's coupling record. Two of them write the same total mass per step, κ (§2.3 and Register 10).

**Table 9.** R10 recording, seeds 11910–12209 (n = 300).

| Arm | Novel viable per event | Viable per event |
|---|---|---|
| none (routing not recorded) | 0.00008 | 0.01342 |
| single (one label per passage) | 0.00408 | 0.51921 |
| incl (inclusive: gate, syzygy partner, currents) | 0.00452 | 0.49747 |

Single against none: novelty +0.00400 [+0.00386, +0.00415] and viability +0.50579 [+0.49916, +0.51206], at 98.75%. Both DIFFER. Recording matters, and without it routed output is almost never viable.

Inclusive against single: novelty +0.00044 [+0.00023, +0.00065] and viability −0.02173 [−0.02950, −0.01403], at 98.75%. Both DIFFER. Spreading each passage over its gate, its syzygy partner and its currents raises novelty and lowers viability: the same trade seen in §5.9 and §5.10. The currents are those of the `INITIAL_ZONES` encoding (§2.1).

### 5.12 Refrain (R11)

Register 11 adds a traversal memory that decays by 1% per routed step and pulls processing toward pairs already traversed. The pull is either capped at 0.2 or uncapped.

**Table 10.** R11 refrain, seeds 12210–12509 (n = 300).

| Arm | Return rate | Saturation | Novel viable per event | Viable per event |
|---|---|---|---|---|
| canon (no pull) | 0.82304 | 0.00957 | 0.00400 | 0.51768 |
| cap (0.2) | 0.82293 | 0.00957 | 0.00403 | 0.52053 |
| uncap | 0.83983 | 0.01432 | 0.00262 | 0.50732 |

The registered test that the capped pull raises return rate is NOT SUPPORTED (−0.00011, 97.5% interval [−0.00014, −0.00008]). Return rate was already about 0.82 without the pull, so the diagnostic had little room to move. The uncapped pull raises saturation relative to the capped pull (+0.00475 [+0.00461, +0.00489]), which is SUPPORTED as the claim that the ceiling lowers saturation. The refrain proposal is not supported in its registered form, and it needs a diagnostic that can move before it is tested again.

### 5.13 Residual subject (R12)

Register 12 keeps a slow summary of visited zones, decaying by 0.1% per routed step, and never feeds it to a scoring step. Two checks were registered. Identity: output sequences with and without the summary are identical for all 300 seeds (0 mismatches). Faithfulness: the summary's correlation with the histogram of the trailing 1 000 routed steps, averaged over checkpoints, is 0.99468 (95% interval [0.99461, 0.99476]). This meets the registered FAITHFUL rule.

The faithfulness figure needs a caveat. Both quantities summarise the same walk, which visits a small set of zones, so a high correlation is expected even from an uninformative summary. No shuffled-summary control was registered. The result shows that the summary tracks the walk. It does not show that it tracks the walk better than a null would.

### 5.14 In-degree control (R13)

Register 13 compares the canonical base (C1), the degree-preserving shuffle (C5), and a random base with the canonical in-degree of every zone (RI).

**Table 11.** R13 in-degree control, seeds 12810–13109 (n = 300).

| Arm | Novel viable per event | Viable per event |
|---|---|---|
| C1 (canonical) | 0.00416 | 0.51834 |
| C5 (shuffle) | 0.00452 | 0.44962 |
| RI (in-degree only) | 0.00379 | 0.54696 |

RI against C1 is −0.00037 for novelty [−0.00057, −0.00017]. C5 against RI is +0.00073 [+0.00054, +0.00092]. The verdict is BEYOND IN-DEGREE. A random base with the canonical in-degree has less novelty than the canonical base, and the shuffle exceeds it. In-degree alone does not account for the shuffle's novelty gain.

RI differs from C5 in out-degree, in self-loop count and in where the canonical weights sit. The test therefore does not show which of these carries the effect. It also does not test the connection–viability trade of §5.10. R13 addresses the shuffle's novelty gain, not that trade, and the paper does not claim that the trade is due to in-degree.

### 5.15 Per-step reading (post hoc, not registered)

The registered measure is per event, and Registers 8 to 10 change the event rate. To check how far the per-event contrasts reflect that, the same runs were recomputed per 1 000 steps after the registered analysis. These figures are descriptive and are not registered tests.

**Table 12.** Novel viable and viable output per 1 000 steps.

| Register and arm | Novel viable per 1 000 steps | Viable per 1 000 steps |
|---|---|---|
| R8 D+ | 2.61 | 338 |
| R8 D0 | 2.67 | 135 |
| R8 Dm | 2.63 | 92 |
| R8 L | 0.04 | 0.07 |
| R9 densities 0.2 / 0.4 / 0.6 / 0.8 / 1.0 | 0.82 / 6.29 / 18.55 / 36.08 / 51.91 | — |
| R10 none / single / incl | 0.05 / 2.64 / 2.93 | — |
| R11 canon / cap / uncap | 2.59 / 2.61 / 1.70 | — |

Per step, the novel viable output of D+, D0 and Dm is the same within 3%. The per-event novelty rise in D0 and Dm therefore comes from the lower event count. What intensity feedback changes is the volume of viable output, which falls by about three-quarters when the feedback is removed. Inclusive recording gives about 11% more novel viable output per step than single labelling. The uncapped refrain reduces novel viable output per step. These readings are candidates for a further registration.

### 5.16 External stream read back at exits (R14)

§7 proposed a second disjunctive test: that the record, read back at exits, follows an input the model does not have. Register 14 adds that input. At each step, with probability 0.1, one unit of external input is written to a cell of the processing record chosen uniformly from the 100 cells. Desire and routing both read this record. For each zone the stream written from it is compared with the routed outflow from it, and the registered statistic is the Spearman correlation across the ten zones, per run. The test used seeds 13110–13409 with 300 runs per arm: a base arm with no stream, a stream arm, and a consistency arm that records no routing (`REGISTER_14_EXTERNAL_STREAM.md`, sealed at `4c4c0e67`; `REGISTER_14_RESULT.md`).

The primary is NOT SUPPORTED. The mean correlation is −0.00647, with a 95% interval of [−0.04441, +0.03239] over 300 seeds, none excluded. Routing outflow does not rank the zones as the stream does. The stream is close to uniform across zones (59 451 to 60 286 units per zone, pooled), so the ranking has little to follow. Routed outflow per unit of stream varies from 13 to 30 across zones, and that variation comes from the walk. The per-run correlation between stream outflow and final-zone exit counts is also near zero (mean −0.00489, [−0.04343, +0.03436]).

The stream also changes what the model does, and the readback is confounded with that. It writes the record that desire's walks read, so it alters the walks and with them the routing outflow. The design cannot separate the two, and no decoupled null was registered. The verdict is reported as it stands. A readback alone would need a version of the test in which the stream does not reach desire's walks.

**Table 13.** Stream arm against base, paired by seed. Descriptive, not registered.

| Outcome | Base | Stream | Difference [95% interval] |
|---|---|---|---|
| Events per run | 12 968 | 12 968 | 0 (identical in every run) |
| Novel viable per event | 0.00418 | 0.00948 | +0.00531 [+0.00512, +0.00549] |
| Viable per event | 0.52162 | 0.97217 | +0.45055 [+0.44551, +0.45555] |
| Novel viable per run | 54.2 | 122.9 | — |
| Distinct outputs per run | 288 | 288 | — |

Adding the stream raises viable output per event from about half of events to almost all of them. This was not predicted. The stream changes which tuples desire visits, through W_t. Viability is defined on W_d, which the stream never writes, so the change lies in the visited tuples and not in the viability rule. The cause is not established here and would need a registration of its own. The event count is identical in every run, as expected, since the event draw depends only on intensity. The 288 distinct outputs in every run match the canonical ceiling of §5.8. The per-arm means and these checks were computed after the registered analyser ran, and they are descriptive.

---

## 6. Discussion [THEORY — each claim marked as tested or as a reading]

The tests in §5.9 to §5.14 bear on the claims below. Each claim is marked either as tested, with the register that tested it, or as a reading.

**A trade across topologies (tested: R9).** Connection, measured as novelty, and viability, measured on desire's own endorsements, trade against each other across the density family. The trade belongs to the family, not only to the canonical arrangement, and the complete graph is its dense end. This is the registered content of the claim that the diagram does not maximise connection and viability together.

**Degree and arrangement (tested: R13).** In-degree was the candidate that R5 did not test. R13 tests it, and in-degree alone does not reproduce the shuffle's novelty gain. Something beyond in-degree carries a novelty difference. What that is remains unidentified, because R13's comparison group differs from the shuffle in out-degree, self-loops and weight placement.

**Positive flow (tested: R8).** Each of the three commitments of §3.0 has a measurable consequence. Intensity feedback changes the event rate and, with it, the volume of viable output (§5.15). Additive endorsement, when removed, collapses novelty and viability. That collapse is partly definitional, since viability is defined on the endorsements. The paper's position is that desire is modelled as productive in these three senses, and that the model responds to each. It does not follow that desire is productive in Deleuze and Guattari's sense. That is an interpretive claim, and it is not tested.

**Deterritorialisation as a change of regime (reading; R3 and R6).** Rewiring can be read as a deterritorialising move, in which the codes that bind zones to their exits are loosened one swap at a time. On the registered path, the novelty response is localised at grid resolution, between β = 0.02 and 0.05 (§5.3). That is a change of regime on the path. It is not a gradient to be climbed, because the response plateaus, and it is not a discontinuity the study has shown.

**The complete graph as a body with every connection open (reading).** In Deleuze and Guattari's terms, a body without organs is a body without a fixed organisation, in which every connection is open and nothing holds together. The complete graph can be read as such a body. Its measured content is 0.080 novel viable outputs per event and 0.16 viable outputs per event, and the density-1.0 arm of Register 9 reproduces both. The reading is a way of seeing the numbers and adds no evidence.

**What the trade means for desire (reading, with a tested dependence).** Viability is defined on desire's own endorsements, so a diagram that routes desire into pairs desire has not endorsed is less viable by definition. Register 8 shows the dependence directly: removing additive endorsement moves viability more than any other change tested, and a different viability definition would move the trade. Every result is therefore reported with its viability counterpart.

---

## 7. Three further syntheses [tested; each proposal with its result]

Deleuze and Guattari's three syntheses frame the tests in this section. The first, connective synthesis, is what the model does: desire endorses couplings, and processing routes through them. The other two were not implemented before this programme. Each proposal is given here with the test that was registered and what it showed.

**Disjunctive synthesis, recorded inclusively (tested: R10, in part).** The proposal was that inclusive recording, writing each passage under every relation it realises, would change novelty and viability against one label per step and against no recording. Recording matters at all: without it, viable output is almost absent (0.013 against 0.519). Inclusive recording raises novel viable output per event (+0.00044) and lowers viability (−0.022), with total recorded mass held constant. Per step, the rise is about 11%. The second test, which reads the record back from an external stream, is reported in the next paragraph.

**Disjunctive synthesis, read back from an external stream (tested: R14; not supported).** The second test asked whether the record, read back at exits, follows an external input. An input the model did not have was added (§5.16). Routing outflow does not rank the zones as the stream does (mean ρ = −0.006, [−0.044, +0.032]), so the proposal is not supported in this form. The readback cannot be separated from the stream's effect on desire's walks, so the result says only that routing does not follow the stream's distribution.

**The refrain (tested: R11; not supported as registered).** The proposal was that consolidating repeated segments, with a decay on each territory and a ceiling on its pull, would give the walk a rhythm of departure and return without saturation. The capped pull did not raise the registered return rate. That diagnostic was already near its ceiling, so the test could show little. The ceiling did reduce saturation relative to no ceiling. The refrain proposal stays open in its current form, and its diagnostic needs redesign before a further registration.

**The residual subject (tested: R12, faithfulness and identity).** The proposal was that a slow summary of visited zones could be faithful to the walk without steering it. The identity check holds: with the summary, the output sequence is unchanged for every seed. Faithfulness is high. Both quantities summarise a walk concentrated on few zones, so the figure is weaker evidence than it looks, and no null comparison was registered. An effect test is absent by design, because the summary is not allowed to steer.

The three proposals share one constraint. Each was tested on fresh registered seeds with decision rules fixed in advance, and each is reported with viability next to novelty. None is evidence for the others.

---

## 8. What the experiments do not show

1. **One model, one parameter set and one viability definition.** Other substrates, parameter values and definitions are untested, and the trade-off may change with them.
2. **The break-point test locates a sharp transition at grid resolution only** (§5.3). It does not test a discontinuity, and no finer grid is registered.
3. **The rewiring path is one nested stream per seed.** Other paths between the topologies are not tested.
4. **The cause of the shuffle's novelty gain is not identified.** In-degree alone is excluded (R13). Out-degree, self-loops and weight placement are not separated.
5. **The first-swap question is unresolved** (§5.7). The paper does not identify a swap as the carrier of the viability loss, and it does not test additivity.
6. **Gate evaluations are a proxy for processing work.** They are not energy, time or memory.
7. **Per-event measures depend on run length and on event rate.** The complete graph's per-event rate depends on T (§5.8). The intensity arms of Register 8 change the event rate, so their per-event contrasts must be read with §5.15.
8. **The metric results (§5.5) are null at the registered power.** They rule out only associations of about that size or larger.
9. **The readings in §6 are not evidence.** Each is marked as tested or as a reading, and the tested ones are limited to their registered contrasts.
10. **The per-step readings (§5.15) are post hoc.** They identify what to test next and are not findings.
11. **The refrain diagnostic was at its ceiling**, so R11 could not show a rise in return rate. A registration with a diagnostic that can move is needed.
12. **The residual-subject faithfulness has no null comparison**, and the high value partly reflects how concentrated the walk is.
13. **The external-stream readback is confounded with the stream's effect on desire's walks** (§5.16). The stream is an input the model did not have, and no decoupled null was registered.
14. **Register 10 uses one of two current encodings in the pinned source** (§2.1). The other encoding is untested.

---

## 9. Conclusion

Desire routed through the Numogram does more than desire alone, and more than the same flow routed through a shuffle or through a random graph with the same out-degree. The canonical arrangement does not maximise novelty. It keeps viability higher than its shuffle and trades a small amount of novelty for a large amount of viability. That trade is present across a family of topologies (Register 9). Its cause is not in-degree alone (Register 13).

The three positive-flow features of §3.0 each have a measurable consequence (Register 8). Recording matters, and inclusive recording shifts the trade toward novelty (Register 10). The refrain proposal is not supported in its registered form, and the residual-subject proposal is faithful but has no effect test by design.

The theory that follows is a reading. The tests in §5.9 to §5.14 bear on its claims without establishing it. The external-stream test for the second §7 proposal was run (Register 14, §5.16). Routing outflow does not follow the stream's distribution across zones, and adding the stream changes which outputs are viable.

---

## Declarations

- Author and ORCID: **[to be supplied by the author]**
- Affiliation: **[to be supplied by the author]**
- Funding: **[to be supplied by the author]**
- Competing interests: **[to be supplied by the author]**
- Primary Numogram source for the zone names and currents (§2.1): **[to be cited by the author]**
- Data and code availability: repository https://github.com/adrianjohnsaker-wq/Amelia-0.4 (branch `ccr-83ef0e91-9ph8x3`). Persistent archive DOI: **[not yet minted; to be created at deposit and inserted here]**. Repository visibility: **[to be confirmed]**.
- AI-use disclosure: **[wording to be taken from the selected journal's policy once the journal is chosen]**.

---

## References

Deleuze, G., & Guattari, F. (1983). *Anti-Oedipus: Capitalism and Schizophrenia* (R. Hurley, M. Seem, & H. R. Lane, Trans.). University of Minnesota Press. (Original work published 1972.)

Deleuze, G., & Guattari, F. (1987). *A Thousand Plateaus: Capitalism and Schizophrenia* (B. Massumi, Trans.). University of Minnesota Press. (Original work published 1980.)

**[Numogram primary source: to be added by the author.]**

---

## Appendix — registers and sealed commits

Full commit hashes. Each seal is the registration file's commit, made before the registered run. Result commits are the commit of the result document. The complete index, with per-seed files and scripts, is in `REVIEW_INDEX.md`.

| Register | Subject | Seeds | Seal (registration) | Result document (commit) |
|---|---|---|---|---|
| R1a | complete-graph control (H1: CC − C7) | 8570–8689 | `a4e6a9c0b7939f12128e193c4fc82f001f128f97` | `REGISTER_1_RESULT.md` (`f807e5095581508ef030858a492586be8782ff1a`) |
| R1b | topology test (H2: C1 − C5) | 8330–8389 | `136b990f7386a9b3c874798a4b6898046ea9822f` | `TOPOLOGY_TEST_RESULT.md` (`849e74c652c91caa41aafd6650c12b53aefc9c12`) |
| H-open | open-topology test (C7 − C1) | 8390–8449 | `97488d49e912c25cb1c8fc676d6c1a424770fac0` | `TOPOLOGY_OPEN_TEST_RESULT.md` (`4a5e559115d488eddf0c5c18698f78050e32e3c8`) |
| R2 | topological mechanism | 8690–8809 | `be2e92b880c861b9c2c920b069a44d69010f962d` (analyser `4fc20b506ffe98e49ed0de4a7950dd9ac990b971`) | `REGISTER_2_RESULT.md` (`c34485cff2941e1ee35f1b287ffa1dc772462bec`) |
| R3 | rewiring sweep | 8810–9209 | `c700bef305f257ebdc28e470fa2c31a42a3333e9` | `REGISTER_3_RESULT.md` (`23852b0260253ef9d4a867fb651fffc6ab02368a`) |
| R4 | cost of processing | 9210–9809 | `ba489191bdc5d7188d8a977416c6b91c8e2d6460` | `REGISTER_4_RESULT.md` (`159566e58ee063878a9c961a05b320b48c684d85`) |
| R5 | out-degree controls | 9810–10209 | `b5a374915efa3788b2c5f2a9cfe67a0e81c0c656` | `REGISTER_5_RESULT.md` (`0f6eb0f7a23f22d75d41d76788f6e62fda2ac6a8`) |
| R6 | break-point test | 10210–11009 | `be30cde4c8b1fafd5ccf4c78673f5d5d303694b3` | `REGISTER_6_RESULT.md` (`d748f6608df242f34a96bde016a0c0427a758a1b`) |
| R7 | first-swap ablation | 11010–11409 | `bf192e8ae4b49e8f2a88efb961eb1e710b18fdef` | `REGISTER_7_RESULT.md` (`4f87773f4a583f62f3bf9c1f98850fea683a4192`) |
| — | corrected blueprint | — | `79105b773290f1707d4680fb4f820efaf11aa50a` | `PAPER_BLUEPRINT_CORRECTED.md` |
| — | claims audit | — | `70e1cb1339a09a121cfde31cb209cae6d787d67c` | `FINDINGS_FRAMING.md` and `FINDINGS_CLAIMS_AUDIT.md` |

### Registers 8–13

| Register | Subject | Seeds | Seal (registration) | Result document (commit) |
|---|---|---|---|---|
| R8–R13 | positive-flow features; density family; recording; refrain; residual subject; in-degree control | 11410–13109 | `255d3cc5` (`REGISTER_8_13_PROGRAMME.md`; with `flow12.py`, `run13.py`, `analyze_register8_13.py`) | `REGISTER_8_13_RESULT.md` (`f574421f383499e7e3368279538bf17384b8f6d6`) |

### Register 14

| Register | Subject | Seeds | Seal (registration) | Result document (commit) |
|---|---|---|---|---|
| R14 | external stream read back at exits | 13110–13409 | `4c4c0e67` (`REGISTER_14_EXTERNAL_STREAM.md`; with `flow14.py`, `run14.py`, `analyze_register14.py`) | `REGISTER_14_RESULT.md`; data and analysis `09f07ca5` |
