# Routing Desire Through the Numogram: What Processing Adds to a Productive Flow

*Pre-registered experiments in an artificial life substrate, with the registered results of the corrected output rule*

Working draft v0.9 for internal review. **This version supersedes v0.7.** Registers R1–R13 in v0.7 ran under the v5 output rule, which discarded the desire walk's later choices from the output whenever processing was on (§4.3). Those results are withdrawn from the claims of this paper. This version reports the registers run under the corrected rule (v6): Registers 16, 17, 18, 20 and 21. Register 21, the length-matched control, changes the central claim (§5.5). Empirical sentences follow the result documents in the repository. Sections marked *reading* are interpretation and are not tested.

---

## Abstract

Gilles Deleuze and Félix Guattari describe desire as productive: it couples flows and does not wait for a lack to be filled. We ask whether routing a desire flow through the Numogram, a ten-zone diagram whose canonical arrangement has 25 directed gates outside its self-loops, increases creative output in an artificial life substrate. Creative output is measured as **novel viable output**: a four-zone output tuple that has not occurred earlier in the run, whose adjacent zone pairs are all coupled by desire's own endorsements. Output is also reported per event, and viability is reported beside novelty throughout.

Routing through the gates raises novel viable output per event from 0.00139 to 0.00203 (difference +0.00064, 98.75% interval [+0.00046, +0.00082]). It raises viable output per event from 0.49 to 0.90 (Register 16). This comparison does not hold output length fixed, and at matched length the result reverses (§5.5). The Numogram's particular arrangement is not yet shown to add to this. A degree-preserving shuffle of the gates gives more novelty per event, but when the shuffle is matched to the canonical arrangement on which zone pairs are reachable through the gates, the difference disappears (Register 17). The canonical arrangement leaves 16 of the 90 ordered zone pairs unreachable through its gates, and routes between those pairs take non-gated jumps. Reachability accounts for the arrangement contrast at the resolution tested. A connection–viability trade across a density family, reported in an earlier draft, does not hold under the corrected rule: novelty falls with density, and viability does not fall (Register 18).

A length-matched control (Register 21, §5.5) changes the reading. At matched output length, routing lowers novel viable output per event (routing minus unrouted walk: −0.00118, 97.5% interval [−0.00127, −0.00110]), and viability is essentially unchanged (+0.0018). Once output length is held fixed, routing does not raise creative output in this substrate, and Register 16's novelty gain is explained by length. The Numogram's specific arrangement is not supported either: it does not add novelty beyond its reachable set and path structure (Register 17; Register 20, §5.4), and Register 20's jump check failed.

---

## 1. Introduction

The aim of the study is that the Numogram, and processing through it, increase creative production. The study asks what that claim requires in a substrate where it can be tested, and what the tests show.

Desire in this paper is a productive flow. It connects, records and endorses, and it does not need an absent object to run. The aim does not require a theory of desire to be settled. It requires that the amount of creative output rises when the flow is routed through the diagram, and that the rise is attributable to the diagram rather than to something else in the model.

Three questions organise the results.

- **Q1.** Does routing the desire flow through the Numogram's gates add novel viable output, compared with the same flow without routing? (§5.1.)
- **Q2.** Is any such addition due to the Numogram's arrangement, beyond the reachability its gates provide and beyond the degree sequence? (§5.2 and §5.4.)
- **Q3.** Does the connection–viability trade reported in an earlier draft hold when the output is formed by routing? (§5.3.)

Each test was registered and its seed set and decision rule were fixed before it was run. The seeds of each register are disjoint from those of every other register. The registrations and their result documents are indexed in the appendix.

---

## 2. The Numogram as used

### 2.1 Zones

The pinned source encodes ten zones, indexed 0 to 9. The syzygy partner of zone *z* is zone 9 − *z*. The names and currents in the encoding are those of the pinned source's `INITIAL_ZONES` table, which is not a published reference. The primary source for the zone names should be cited before submission (Declarations).

### 2.2 Gates

The canonical gate set has 29 directed gates, four of which are self-loops (at zones 0, 1, 3 and 9). Routing uses the 25 non-loop gates only. Under this gate graph, 74 of the 90 ordered pairs of distinct zones are reachable by a gate path, and 16 are not. The longest shortest gate path has five hops.

The gate set is the object under test. The degree sequence, the reachable pairs and the path lengths are properties of the arrangement, and the controls of §5.2 separate them.

### 2.3 What routing uses

Under the corrected rule, the routing of an output uses the gate graph and the processing record W_p, and it does not use the Numogram's learned transition tensor. The tensor remains in the pinned code and does not route outputs in the registered model. Earlier descriptions of the processing step as a learned transition system apply to the v5 rule and are withdrawn with it.

---

## 3. The model

### 3.1 Events and intensity

At each step of a run of T = 20 000 steps, an event occurs with probability σ(b₀ + b₁·I), where σ(x) = 1/(1 + e^(−x)), b₀ = −1.0, b₁ = 0.1, and I is intensity. Intensity decays by a factor (1 − λ) each step, with λ = 0.02, and rises by γ = 0.5 at each event. Events, and their times, are the same across routing conditions for a given seed. Events run at about 0.65 per step.

### 3.2 Desire's walk and endorsement

At an event, desire draws a four-zone walk. The first zone is drawn uniformly. Each later zone is drawn with probability proportional to W_t[s][j] + ε, where W_t = W_d + W_p, ε = 0.05, and W_d is desire's endorsement matrix. Desire then endorses one ordered pair (a, b), drawn with probability proportional to W_t[a][b] + ε, and sets W_d[a][b] ← W_d[a][b] + 1. Nothing in this rule rewards absence or need. The walk and the endorsement are the same in every condition of Registers 16 to 18.

### 3.3 Routing

Under the corrected rule (v6), the walk supplies the destinations of the flow and routing supplies its route.

1. The four walk zones s₀, s₁, s₂, s₃ are drawn as in §3.2, and the later choices are kept.
2. For each consecutive pair of walk zones (a, b), the route R(a, b) is the shortest gate path from a to b. Among shortest paths, the chosen one maximises the sum over its gates of (w + W_p), where w is the canonical weight. Remaining ties are broken lexicographically.
3. If no gate path from a to b exists, the route is the direct jump (a, b). A jump is **non-gated**: it adds nothing to W_p and is counted separately.
4. The output is the flow: s₀ followed by the intermediate zones of each route. Its length is variable.
5. Each gate traversed adds κ = 1.0 to W_p at that gate. Routes for an event use the W_p that stands at the start of that event.

Under this rule the output records every zone the flow passes through, so an output is longer than the four-zone tuple of the raw walk. Without routing (processing off), the output is the raw four-zone walk.

### 3.4 Novelty and viability

An output is **novel** if the full output tuple has not occurred earlier in the run. An output is **viable** if each adjacent pair (a, b) in it has W_d[a][b] ≥ θ, where θ is the lower median of the positive entries of W_d at production time. Novelty and viability are counted per run and reported per event. The main outcome is **novel viable output per event**, and **viable output per event** is reported beside it.

Two properties of this definition bear on the comparisons. First, output length differs between routed and unrouted outputs, and the novelty of a longer tuple is easier to achieve, so a difference in novelty between routed and unrouted arms is partly a difference in length. No length-matched comparison is registered (§7). Second, viability asks whether each adjacent pair is endorsed by desire, so an output routed through endorsed pairs is viable by construction more often than one that is not.

---

## 4. Registers, status and withdrawals

### 4.1 Registers under the corrected rule

| Register | Question | Seeds | Status |
|---|---|---|---|
| R16 | Processing against none; canonical against shuffle (baseline) | 13710–14009 | Analysed; in this paper (§5.1, §5.2) |
| R17 | Reachability-matched control for the arrangement contrast | 14010–14309 | Analysed; in this paper (§5.2) |
| R18 | Density family under the corrected rule | 14310–14609 | Analysed; in this paper (§5.3) |
| R20 | Numogram against a reachability- and path-matched comparison | 14910–15209 | Analysed; in this paper (§5.4) |
| R21 | routing against a length-matched unrouted walk | 15210–15509 | Analysed; in this paper (§5.5) |

### 4.2 Registrations not in this paper

Register 14 (external stream) and Register 15 (canonical-weighted stream) ran under the defective rule and are withdrawn until the readback test is run on a corrected model. Register 19 (routed output feeding back into intensity) is recorded in the repository and is not part of this paper.

### 4.3 Withdrawn results: the v5 output rule

In the v5 rule, the output was the first walk zone followed by routing-system transitions. The desire walk's later choices were discarded whenever processing was on. The defect was found when Register 15 showed identical outputs with and without a stream. It was confirmed as unintended and is now corrected.

Registers R1–R13 all ran under this rule. Their results, including the shuffle's novelty gain (R1b, R13), the rewiring path (R3, R6, R7), the metric nulls (R2), the density trade (R9), the recording and refrain results (R10, R11), and the residual summary (R12), are not evidence about the corrected model. They are withdrawn from the claims of this paper. The earlier draft v0.7 remains in the repository for the record.

---

## 5. Results

### 5.1 Routing adds novel viable output (Q1; Register 16)

Register 16 compares three arms on seeds 13710–14009, paired by seed: no routing (NONE), routing through the canonical gates (CANON), and routing through a degree-preserving shuffle of the gates (SHUF).

**Table 1.** Register 16, arm summaries (mean over 300 seeds). Events are identical across arms in every run.

| Arm | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run |
|---|---|---|---|---|
| NONE | 0.49462 | 0.00139 | 18.1 | 509.8 |
| CANON | 0.89951 | 0.00203 | 26.3 | 146.1 |
| SHUF | 0.86975 | 0.00226 | 29.3 | 149.3 |

**Table 2.** Register 16 contrasts, paired by seed, at 98.75%. Verdicts as registered.

| Contrast | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| C1. Novel viable per event, CANON − NONE | +0.000638 | [+0.000458, +0.000821] | differs (positive) |
| C2. Viable per event, CANON − NONE | +0.404889 | [+0.377478, +0.432254] | differs (positive) |
| C3. Novel viable per event, SHUF − CANON | +0.000229 | [+0.000040, +0.000417] | differs (positive) |
| C4. Viable per event, SHUF − CANON | −0.029760 | [−0.042331, −0.017038] | differs (negative) |

Routing through the gates raises novel viable output per event (C1), and it roughly doubles viable output per event (C2). Without length control, Q1 is supported in the sense registered: the routed flow yields more novel viable output than the unrouted flow. §5.5 shows that this gain does not survive matching output length. Two readings must travel with it. The unrouted output is a four-zone tuple and the routed output is longer (§3.4), so part of the novelty difference is a difference in tuple length. And routing reduces the number of distinct outputs per run from 510 to 146: most viable routed output repeats an earlier tuple, and the novel part is a small fraction of it.

C3 and C4 compare two gate arrangements. Their reading depends on reachability (§5.2).

### 5.2 The arrangement contrast follows reachability (Q2; Registers 16 and 17)

The canonical gates leave 16 of 90 ordered pairs unreachable. The degree-preserving shuffle reaches all pairs. In Register 16, canonical routes took non-gated jumps in every run (68 per run), while shuffled routes almost never did. C3 and C4 therefore compare arrangements that differ in reachability as well as in arrangement.

Register 17 adds a control that matches reachability. The reachability-matched shuffle (SHUFR) is a degree-preserving swap chain accepted only where its reachable set equals the canonical set exactly (74 of 90 pairs). It has 16 unreachable pairs, as the canonical arrangement does. Seeds 14010–14309, paired by seed, at 98.75%:

**Table 3.** Register 17 contrasts.

| Contrast | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| C5. Novel viable per event, SHUFR − CANON | −0.000029 | [−0.000191, +0.000131] | not distinguished |
| C6. Viable per event, SHUFR − CANON | +0.004438 | [−0.007464, +0.016695] | not distinguished |
| C7. Novel viable per event, SHUFR − SHUF | −0.000280 | [−0.000449, −0.000105] | differs (negative) |
| C8. Viable per event, SHUFR − SHUF | +0.024063 | [+0.011372, +0.036627] | differs (positive) |

With reachability matched, the canonical arrangement and the matched shuffle are not distinguished on novelty or viability at this resolution (C5, C6). C5's interval is narrow, about ±0.0002 per event, so an arrangement effect on novelty, if present, is small. C6's interval is wide, so the arrangement effect on viability is bounded but not shown to be zero. C7 and C8 show the same reachability effect from the other side: the connected shuffle differs from the matched shuffle, which has the same unreachable pairs as the canonical arrangement.

Register 17 also reports a limit of its own control. Matching the reachable set did not match jump frequency: the matched shuffle takes 63.9 jumps per run and the canonical arrangement 80.6. Jump frequency depends on which desire targets fall on unreachable pairs, and the shuffle changes which those are. Jump frequency is therefore not a pure function of the reachable set.

**Reading for Q2.** Under the corrected rule, the Register 16 arrangement contrast is explained by reachability at the resolution tested. Routing through a gate graph that connects all pairs gives more novelty per event than routing through the canonical graph, and this difference does not survive matching reachability. The Numogram's specific arrangement is therefore not shown to add to the output beyond the reachability it provides. The matching does not control jump frequency, and §5.4 addresses that.

### 5.3 The density family does not show the trade (Q3; Register 18)

The connection–viability trade of the earlier draft was tested under the v5 rule (R9). Register 18 repeats the test under the corrected rule, on seeds 14310–14609, with five densities (0.2, 0.4, 0.6, 0.8, 1.0), uniform weights and the same routing. Density changes the gate set and therefore reachability: at density 0.2, 22 pairs are unreachable and routes jump 835 times per run; at 0.6 and above, every pair is reachable and there are no jumps.

**Table 4.** Register 18 arm summaries (mean over 300 seeds). Events are identical across densities in every run.

| Density | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Unreachable pairs | Jumps per run |
|---|---|---|---|---|---|---|
| 0.2 | 0.86402 | 0.00170 | 22.1 | 112.9 | 22.12 | 835.3 |
| 0.4 | 0.88636 | 0.00225 | 29.2 | 174.0 | 0.88 | 41.8 |
| 0.6 | 0.88503 | 0.00224 | 29.0 | 202.5 | 0.00 | 0.0 |
| 0.8 | 0.89226 | 0.00186 | 24.1 | 196.0 | 0.00 | 0.0 |
| 1.0 | 0.88440 | 0.00152 | 19.7 | 198.6 | 0.00 | 0.0 |

Two primaries, each at 97.5%: the slope of novel viable per event on density, which the trade requires to be positive, and the slope of viable per event on density, which the trade requires to be negative.

- **P1 (novelty rises with density): not supported.** The mean slope is −0.00038 with a 97.5% interval of [−0.00055, −0.00021]. The interval lies below zero.
- **P2 (viability falls with density): not supported.** The mean slope is +0.02333 with a 97.5% interval of [+0.00635, +0.04131]. The interval lies above zero.

Both signs are opposite to the registered direction. The trade across density is not supported under the corrected rule. Above density 0.6 viability is flat, between 0.884 and 0.892. The positive viability slope comes from the sparse end, where routes jump: density 0.2 has the lowest viability (0.864) and the most jumps. Novelty peaks at densities 0.4 and 0.6 and then falls. Distinct outputs level off above 0.6, so the fall at the dense end is in novel viable output per event, not in the number of distinct outputs.

**Reading for Q3.** The density result is a reachability result at the sparse end and a flat-then-declining novelty result above it. It does not give evidence for the earlier trade claim.

### 5.4 Register 20: the Numogram against a path-matched comparison

Section 5.2 leaves one gap. The reachability-matched shuffle matches which pairs are reachable, but not how many jumps a run takes. Jump frequency is an outcome of the walk, and it cannot be fixed by construction, because the walk's choices depend on the routes taken. Register 20 therefore matches reachability and the path-length profile of the gate graph (the histogram of shortest gate-path hop counts), and reports jump frequency as a pre-specified check with a tolerance of 10% of the canonical jump count. The registration fixes the reading in advance: a Numogram-specific claim is made only if the novelty contrast differs positively and the jump check passes. If the jump check fails, the result is reported as a path-matched contrast with unmatched jumps, and no Numogram-specific claim is made. A smoke test on consumed seed 8100 found 29 jumps for the path-matched arm and 108 for the canonical arm, so the jump check is expected to fail. The design is in `REGISTER_20_PATH_MATCHED.md`.

Register 20 ran on seeds 14910–15209 (n = 300), paired by seed, with the reading fixed before the run.

**Table 5.** Register 20, arm summaries (mean over 300 seeds). Events are identical across arms in every run.

| Arm | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Jumps per run |
|---|---|---|---|---|---|
| CANON | 0.90138 | 0.00193 | 25.1 | 143.2 | 62.57 |
| SHUFP | 0.90075 | 0.00186 | 24.1 | 134.5 | 68.91 |

- **P1. Novel viable per event, CANON − SHUFP: not distinguished.** The mean is +0.000074, with a 97.5% interval of [−0.000077, +0.000230].
- **P2. Viable per event, CANON − SHUFP: not distinguished.** The mean is +0.000633, with a 97.5% interval of [−0.008966, +0.010041].
- **Jump check: fails.** Jumps per run are 62.57 for the canonical arrangement and 68.91 for the path-matched shuffle, a difference of 10.1% against a registered tolerance of 10%.

The registration fixed the reading in advance. A Numogram-specific claim requires P1 to differ positively and the jump check to pass. P1 does not differ, and the jump check fails. The Numogram's arrangement therefore does not add novel viable output beyond its reachable set and its hop-count histogram at the resolution tested. P1's interval bounds any such arrangement effect to about ±0.00015 per event, which is smaller than the routing effect of Register 16 (+0.00064). That is a bound, not an equivalence claim, and it does not show the effect is zero.

Two points qualify the result. Jump frequency varies widely by seed (per-seed SHUFP/CANON ratios run from about 0.2 to 8), so the arm means hide a spread that the registration did not model. And the matched construction controls two static properties of the gate graph, not the walk's use of them.

---

### 5.5 Routing does not raise novel viable output at matched length (Q1 with length control; Register 21)

The routed outputs of Register 16 are longer than the unrouted four-zone tuples, and novelty is counted on full tuples. Register 21 removes that difference. For each event in the routed arm (CANON), an unrouted walk of the same length (LEN) is built from the same starting zone, with the desire walk's weights, excluding self-steps, and without gates or W_p. The two arms share one run, so events are identical and output length is identical in every event. Seeds 15210–15509 (n = 300), paired by seed, at 97.5%.

**Table 6.** Register 21, arm summaries (mean over 300 seeds). Mean length is identical in the two arms in every seed.

| Arm | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Mean length |
|---|---|---|---|---|---|
| CANON (routed) | 0.89966 | 0.00191 | 24.8 | 141.5 | 4.0067 |
| LEN (unrouted, matched length) | 0.89783 | 0.00309 | 40.1 | 182.3 | 4.0067 |

- **P1. Novel viable per event, CANON − LEN: differs, negative.** The mean is −0.001184, with a 97.5% interval of [−0.001271, −0.001101].
- **P2. Viable per event, CANON − LEN: differs, positive but tiny.** The mean is +0.001834, with a 97.5% interval of [+0.001375, +0.002298]. The routed arm's viability is 0.2% above the unrouted arm's.

The registered reading was fixed before the run. P1 differs negatively, so the routing claim of Register 16 does not hold at matched output length. Routing reduces novel viable output per event by about 40% relative to the length-matched walk, and per run it reduces novel viable output from 40 to 25 and distinct outputs from 182 to 142. The gain Register 16 reported was a length effect.

The control is one construction, a walk continuation with self-steps excluded. A different unrouted null, such as a uniform zone choice, could give a different result, and this is not tested. Routed and unrouted outputs also differ in which zones they visit and how often those zones repeat, and the control matches length only.

### 5.6 Robustness and variants (Registers 22–25)

Four registrations on fresh seeds test whether the Register 21 result depends on its construction (`REGISTERS_22_25_RESULT.md`).

- **Uniform null (R22).** Routing lowers novel viable output per event against a uniform unrouted null of the same length (−0.00034, 97.5% interval [−0.00041, −0.00027]). The uniform null is almost never viable (0.5% of events against 90% for routing), so this comparison is weaker than the walk-control result and is not read as a second confirmation.
- **A second measure (R23).** Novel connections (adjacent pairs first seen in a viable output) per event: routing is below the walk control (−0.00007) and above the uniform null (+0.00006). The gain is about 5% of the rate and depends on the null. It does not support a routing gain in connection coverage.
- **Feedback variant (R24).** With routed output feeding back into intensity (ζ = 0.05), routing still lowers novel viable output per event against both nulls (−0.00104 against the walk control; −0.00039 against the uniform null).
- **Readback variant (R25).** A stream written to the record does not reach the routed record's zone profile: the rank readback is not supported (mean ρ −0.0009, interval [−0.044, +0.042]). The stream does change the outputs: novel viable output per event rises from 0.0019 to 0.0327, viability from 0.90 to 0.96, and distinct outputs from 140 to 671 per run, with events identical. The stream enters the model through the record's tie-break in routing and through the desire walk's weights, and the registration did not separate the two. Register 26 (§5.7) tests whether the Numogram is involved, and finds that it is not: the stream's novelty appears with routing switched off.

### 5.7 The stream's novelty does not come through the Numogram (Register 26)

Register 26 (seeds 16710–17009, n = 300, six arms, `REGISTER_26_RESULT.md`) separates the stream's two channels: desire's walk, which reads W_t = W_d + W_p, and the routing tie-break, which reads W_p. The no-routing arms are the decisive ones.

- **Without routing, the stream raises novel viable output per event from 0.0014 to 0.054 (P1, 98.75% interval [+0.052, +0.054]).** The effect is about 39 times the baseline and is larger than the effect with routing. The stream's novelty does not need the Numogram.
- **With routing, the stream's effect is smaller (0.031; P2).** Routing lowers the stream-driven novelty, and it raises viability from 0.53 to 0.96.
- **The tie-break channel contributes a small negative amount (−0.0015; P4).**
- **The walk-off arm (P3) is not a clean isolate.** Switching off the walk's reading of W_p also changes routing's regime (viability falls to 0.13, mean length rises to 5.7), so P3 is reported as registered and not used for the conclusion.

The conclusion is that the stream's novelty is a property of the desire walk reading a record, not of the Numogram.

## 6. Discussion

**Tested.** Routing through the canonical gate graph raises novel viable output per event above a flow without routing (Register 16, C1), but this gain is a length effect: at matched output length, routing lowers novel viable output per event (Register 21, P1). Routing raises viable output per event slightly at matched length (P2). Under the corrected rule, the arrangement contrast of the baseline is explained by reachability (Register 17). The connection–viability trade across density does not hold (Register 18). Each claim is limited to its register's seeds and conditions.

**Reading: the aim.** The aim of the study is that the Numogram and its processing increase creative production. On the evidence, the aim does not hold in this substrate once output length is held fixed. Routing through the Numogram's gates raises novel viable output relative to no routing (Register 16), but only because routed outputs are longer. At matched length, routing lowers novel viable output per event (Register 21). The Numogram-specific claim is not supported either: the arrangement contrast is explained by reachability (Register 17), and a comparison that also matches path structure finds no novelty difference (Register 20). Register 20's jump check failed, so it is not a jump-matched comparison.

**Reading: desire as a productive flow.** That desire increases creative production is taken here as the setting, not as a finding. The model makes desire productive in three senses (intensity feeds events, endorsement is additive, and there is no lack term), and routing acts on the flow those senses produce. The paper does not show that desire is productive in Deleuze and Guattari's sense.

**Reading: what routing does to outputs.** Routing makes outputs longer, which raises their novelty as counted (Register 16). At matched length, routed outputs repeat earlier tuples more often: 142 distinct outputs per run against 182 for the walk (Register 21). The registers do not identify the mechanism of that repetition. The record of routed passages, which steers later routes through the same gate paths, is a candidate and is not tested here.

**Reading: the novelty–repetition trade under routing.** Routing raises novel viable output per event but reduces distinct outputs per run, so much of the viable output repeats. A measure of creative production that rewards novelty alone would count the rise; one that rewards distinct outputs would not. The paper reports both.

---

## 7. What the experiments do not show

1. **One substrate.** The results hold for the v5 parameters, the v6 routing rule, and the canonical gate set with its reachable pairs. Other substrates and parameter values are untested.
2. **Output length is matched in Register 21 only.** Registers 16 to 20 compare arms whose outputs differ in length. Register 21 is the length-matched test, and its control is one construction (§5.5).
3. **The Numogram's arrangement is not shown to matter beyond reachability and path structure.** Register 17 explains the arrangement contrast by reachability. Register 20 (§5.4) matches path structure as well, and finds no novelty difference at the resolution tested. Its jump check failed, and frequency of jumps was not matched by construction.
4. **Jump frequency is not matched by construction** (Register 17, §5.2).
5. **The density trade is not supported under v6** (Register 18). The earlier trade claim is withdrawn.
6. **Viability is a modelling choice.** It is defined on desire's own endorsements, so routing through endorsed pairs is viable by construction more often. A different viability definition would move the results.
7. **Registers 14 and 15 are not included.** They ran under the defective rule and are withdrawn until a corrected readback test is run.
8. **The readback test is run once, under the corrected rule (Register 25, §5.6), with a clear result.** The stream reaches the outputs and changes their novelty; the rank readback of the record against the stream's origins is not supported. The effect enters through the whole model, not through routing alone.
9. **The earlier registers R1–R13 are withdrawn.** They ran under the v5 output rule and are not evidence about the corrected model.
10. **The zone names come from one encoding.** The second encoding in the pinned source is not used.

---

## 8. Conclusion

In this artificial life substrate, routing a desire flow through the Numogram's gates raises novel viable output per event above the same flow without routing, but that gain is a length effect. At matched output length, routing lowers novel viable output per event and per run, and leaves viability essentially unchanged (Register 21). The Numogram's arrangement does not add novelty beyond its reachable set and path structure (Registers 17 and 20), and Register 20's jump check failed. The connection–viability trade of an earlier draft does not hold under the corrected rule (Register 18).

The paper therefore does not support the aim that the Numogram and its processing increase creative production in this substrate. What it supports is narrower: routing increases the length of outputs and the number of viable outputs, and at matched length it makes outputs repeat more often.

---

## Declarations

- Author and ORCID: **[to be supplied by the author]**
- Affiliation: **[to be supplied by the author]**
- Funding: **[to be supplied by the author]**
- Competing interests: **[to be supplied by the author]**
- Primary Numogram source for the zone names (§2.1): **[to be cited by the author]**
- Data and code availability: repository https://github.com/adrianjohnsaker-wq/Amelia-0.4 (branch `ccr-83ef0e91-9ph8x3`). Persistent archive DOI: **[not yet minted; to be created at deposit and inserted here]**. Repository visibility: **[to be confirmed]**.
- AI-use disclosure: **[wording to be taken from the selected journal's policy once the journal is chosen]**.

---

## References

Deleuze, G., & Guattari, F. (1983). *Anti-Oedipus: Capitalism and Schizophrenia* (R. Hurley, M. Seem, & H. R. Lane, Trans.). University of Minnesota Press. (Original work published 1972.)

Deleuze, G., & Guattari, F. (1987). *A Thousand Plateaus: Capitalism and Schizophrenia* (B. Massumi, Trans.). University of Minnesota Press. (Original work published 1980.)

**[Numogram primary source: to be added by the author.]**

---

## Appendix — registers under the corrected rule

Full commit hashes. Each seal is the registration's commit, made before the registered run. Result commits are the commit of the result document.

| Register | Subject | Seeds | Seal (registration) | Result document (commit) |
|---|---|---|---|---|
| R16 | v6 baseline: processing and arrangement | 13710–14009 | `360ab585` (`REGISTER_16_V6_BASELINE.md`) | `REGISTER_16_RESULT.md` (`261edbff`) |
| R17 | reachability-matched control | 14010–14309 | `8ebfcd65` (`REGISTER_17_REACHABILITY_CONTROL.md`) | `REGISTER_17_RESULT.md` (`5bb753f8`) |
| R18 | density family under v6 | 14310–14609 | `408422fd` (`REGISTER_18_DENSITY_V6.md`) | `REGISTER_18_RESULT.md` (`00887825`) |
| R20 | Numogram against path-matched comparison | 14910–15209 | `dd6b2682` (`REGISTER_20_PATH_MATCHED.md`) | `REGISTER_20_RESULT.md` (to be recorded at its commit) |

Module and rule: `flow16.py` (routing, v6), `SPEC_v6_ROUTING.md`. Runners and analysers: `run16.py`, `analyze_register16.py`, and the corresponding files for R17 and R18.

### Withdrawn under the v5 rule

R1–R13 (seeds 8330–13109) and R14 (seeds 13110–13409) and R15 (seeds 13410–13709): ran under the v5 output rule, which discarded the desire walk's later choices. Their result documents are in the repository and are not evidence about the corrected model.

| R21 | routing against a length-matched unrouted walk | 15210–15509 | `6388ad3e` (`REGISTER_21_LENGTH_MATCHED.md`) | `REGISTER_21_RESULT.md` (`analysis_register21.txt`, `register21_15210-15509.jsonl`) |

### Not in this paper

Register 19 (routed output feeding back into intensity) is recorded in the repository and is not part of this paper.
