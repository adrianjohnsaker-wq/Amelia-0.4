# Registration 8–13: tests of the broader claims (§3, §6, §7)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file. Fresh seeds are 11410–13109; seeds 1–11409 were used by Registers 1–7 and are not used here. Outcome data for seeds ≥ 11410 had not been generated or viewed at the time of sealing.

## 0. Why this programme exists

Registers 1–7 answer narrow questions about topology, processing and the rewiring path. Sections 6 and 7 of the manuscript make broader claims that none of those registers tests: a trade between connection and viability across topologies, a reading of in-degree, a set of proposed syntheses, and a stated position on desire as a positive flow. This programme turns each of those claims into a measurable contrast and fixes its decision rule before the data exist.

| Claim in the manuscript | Register | Test |
|---|---|---|
| §3: desire is a positive flow (intensity raises the event rate; endorsement strengthens what exists; no term rewards absence) | R8 | Remove or reverse each positive feature in turn |
| §6 "A trade, not a maximum" | R9 | Trade-off across a density family of topologies |
| §6 "in-degree is the obvious candidate" | R13 | In-degree-only control against the shuffle |
| §7 disjunctive synthesis, recorded inclusively | R10 | Inclusive vs one-label vs no recording (mass held constant) |
| §7 refrain (consolidated return, with decay and ceiling) | R11 | Consolidation with a ceiling, and without one |
| §7 residual subject (faithfulness; no steering) | R12 | Faithfulness of a slow summary; identity of outputs with and without it |

The second §7 test (an external stream into which the record is read back) needs an input the model does not have. It is **not** registered here and remains untested.

## 1. Model and code

- Base model: `flow5.py` (v5). Parameters unchanged: T = 20 000, K = 4, ε = 0.05, b₀ = −1.0, b₁ = 0.1, λ = 0.02, γ = 0.5, κ = 1.0, learning rate 0.01.
- Variant module: `flow12.py`, with `run_cfg(seed, cfg)`. Its default configuration reproduces `flow5.run` exactly. This was checked on consumed seed 8100 for the canonical base and the shuffled base: events, viable, novel and novel-viable counts agree exactly. Seed 8100 was used only for this equality and timing check. No outcome was used.
- Runner: `run13.py`. Analyser: `analyze_register8_13.py` (fixed here; not to be changed after data are seen).
- Pinned sources: `Numogram.py` (SHA-256 `2e341b4a…`), `FullNumogram.py` (SHA-256 `b6edbe76…`).

**Zone currents.** `FullNumogram.py` contains two current encodings that disagree: `INITIAL_ZONES` and `CCRU_ZONES`. Table 1 of the manuscript uses `INITIAL_ZONES` (Abyss: 0, 9; Plex: 1, 4, 8; Lemur: 2, 5, 7; Barker: 3, 6). R10 uses the same encoding. The disagreement is reported in the manuscript; the `CCRU_ZONES` encoding is not tested here.

## 2. Arms and definitions

Common to all arms: desire on; processing "orange" (live learning) unless stated; output tuples are four zones; novelty and viability as in §3.4 of the manuscript.

**R8 — positive-flow features (seeds 11410–11609, n = 200).**
- `D+`: canonical model (b₁ = +0.1; endorsement ∝ W_t + ε). The reference.
- `D0`: b₁ = 0. The event rate no longer rises with intensity.
- `Dm`: b₁ = −0.1. The event rate falls with intensity (a depletion-driven rhythm).
- `L`: endorsement ∝ 1 / (W_t + ε). Desire favours pairs it has not yet connected (a rule that rewards absence).

**R9 — density family (seeds 11610–11909, n = 300).** Processing base with round(100·d) cells of the 10 × 10 grid, uniform weight 1.0, self-loops allowed, every zone with at least one outgoing cell. d ∈ {0.2, 0.4, 0.6, 0.8, 1.0}. The d = 1.0 arm is the complete grid with self-loops and uniform weights; it is not the canonical complete graph CC.

**R10 — recording (seeds 11910–12209, n = 300).**
- `none`: routing happens; W_p is not written. Desire cannot see the routing.
- `single`: W_p[a][b] += κ for each routed edge (the canonical rule).
- `incl`: κ is split equally over every distinct pair realised by the passage: the gate (a, b), the syzygy-partner pair (9 − a, 9 − b), and every (c, d) with c in the current of a and d in the current of b. The total written per routed step is κ in both `single` and `incl`, so the contrast is one of distribution, not of amount.

**R11 — refrain (seeds 12210–12509, n = 300).** Traversal counts Tm decay by (1 − ρ) per routed step, with ρ = 0.01, and gain 1 on each traversal. Processing scores gain min(Tm, cap) on each cell.
- `canon`: no pull (the canonical model).
- `cap`: cap = 0.2.
- `uncap`: no ceiling.

**R12 — residual subject (seeds 12510–12809, n = 300).** A slow summary Sig of visited zones: Sig ← (1 − μ) Sig + μ e_z after each routed step, μ = 0.001. Faithfulness is the Pearson correlation between Sig and the histogram of arrivals over the trailing 1 000 routed steps, taken every 1 000 routed steps; the per-run value is the mean over checkpoints.
- `res_off`: canonical.
- `res_on`: canonical with Sig tracked. Sig is never read by any scoring step.

**R13 — in-degree control (seeds 12810–13109, n = 300).**
- `C1`: canonical processing base.
- `C5`: degree-preserving shuffle of the canonical gates (flow5's shuffle; carries weights; keeps in- and out-degree and self-loops).
- `RI`: random base with the canonical in-degree of every zone (sources drawn uniformly, self-loops allowed, no repeated pair, rejected unless every zone has an outgoing gate), with canonical weights permuted over the new positions. It preserves in-degree and not out-degree.

## 3. Outcomes

Per run: novel viable output per event (nvp), viable output per event, events per 1 000 steps, **return rate** (share of routed steps that re-traverse a pair seen in the previous 50 routed steps), **saturation** (share of events whose tuple equals the previous event's tuple), **faithfulness** (R12), and a SHA-256 digest of the full output sequence (R12 identity check).

The seed is the unit of inference. Comparisons are paired by seed.

## 4. Primary tests, intervals and decision rules

**Interval convention.** Percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`. For level α (two-sided), the interval is the sorted bootstrap statistics at indices lo = ⌊B·α/2⌋ and hi = B − 1 − lo. This is the convention used in the analyser. For α = 0.05 it gives 250 and 9 749; for 0.025, 125 and 9 874; for 0.0125, 62 and 9 937; for 0.05/6, 41 and 9 958. The last two differ by one index from the 98.75% indices used in Register 5 (9 936); the difference is immaterial and is reported here so that the convention is explicit.

**R8 (six primaries, Bonferroni, α = 0.05/6 each).** For each v ∈ {D0, Dm, L} and each metric m ∈ {nvp, viable}: contrast v − D+.
- DIFFERS if the interval excludes 0; NOT DISTINGUISHED otherwise.
- No equivalence claim is made; a non-difference is not evidence of no effect.

**R9 (two primaries, α = 0.025 each).** For each seed, the OLS slope of nvp on d (five points), and of viable on d.
- Novelty rises with density: SUPPORTED if the lower bound of the mean slope > 0.
- Viability falls with density: SUPPORTED if the upper bound of the mean slope < 0.
- "Trade across density" is reported as SUPPORTED only if both hold.

**R10 (four primaries, α = 0.0125 each).** Contrasts for nvp and viable: `single − none` and `incl − single`.
- DIFFERS if the interval excludes 0.

**R11 (two primaries, α = 0.025 each).**
- Return rate: `cap − canon`. SUPPORTED (refrain-like return is raised by the pull) if the lower bound > 0.
- Saturation: `uncap − cap`. SUPPORTED (the ceiling reduces saturation) if the lower bound > 0.

**R12 (one primary, α = 0.05).**
- Identity: the number of seeds with a different output digest between `res_on` and `res_off` must be **0**. Any mismatch falsifies the non-steering design and is reported as a failure of the test.
- Faithfulness: mean over seeds of the per-run mean r. FAITHFUL if the lower bound ≥ 0.8; UNFAITHFUL if the upper bound < 0.5; UNRESOLVED otherwise. The thresholds are fixed here and are conventions, not estimates.

**R13 (two primaries, α = 0.025 each), on nvp.**
- `RI − C1` and `C5 − RI`.
- IN-DEGREE SUFFICIENT: lower bound of `RI − C1` > 0 and the interval of `C5 − RI` contains 0. In-degree alone reproduces the shuffle's gain over the canonical base.
- BEYOND IN-DEGREE: lower bound of `C5 − RI` > 0. The shuffle keeps something beyond in-degree that matters for novelty.
- UNRESOLVED otherwise.
- Viability contrasts are reported descriptively with 95% intervals.

**Descriptive, not tested:** per-cell means of all outcomes; events per 1 000 steps; distinct outputs. These are reported and not claimed.

## 5. What would count against the manuscript's readings

- R8: if `D0`, `Dm` and `L` are all NOT DISTINGUISHED from `D+`, the positive-flow features do not matter for the measured outcomes at this resolution. The manuscript would then have to say that the position on positive flow is a modelling commitment with no measured consequence, and it would not be able to claim that the trade depends on it.
- R9: if novelty does not rise, or viability does not fall, with density, the "trade" in §6 is not a general property of density and holds only for the canonical family.
- R10: if `incl` does not DIFFER from `single`, the distribution of recording across relations does not matter here, and the §7 proposal is not supported.
- R11: if the pull does not raise return rate, or the ceiling does not reduce saturation, the refrain proposal is not supported in the form registered.
- R12: UNFAITHFUL or UNRESOLVED leaves the residual-subject claim as a hypothesis about a summary's fidelity, not a result.
- R13: BEYOND IN-DEGREE refutes the reading that in-degree is the candidate explanation; IN-DEGREE SUFFICIENT supports it for novelty only.

## 6. Limits fixed in advance

- The model is one substrate. Results are conditional on the v5 parameters.
- Density arms use uniform weights, so R9 measures topology, not the canonical weights.
- R10's `incl` relations follow the INITIAL_ZONES currents and the syzygy map; the other encoding is not tested.
- R11's pull is one mechanism among many that would give a refrain. Failing it does not exclude others.
- R12 tests fidelity only. Its effect test is absent by design: Sig is not allowed to steer, so no effect on output is expected, and the identity check verifies that.
- No multiplicity correction across registers. Within each register the corrections above apply.

## 7. Run order and seal discipline

1. This file, `flow12.py`, `run13.py` and `analyze_register8_13.py` are committed together. That commit is the seal.
2. Run `python3 run13.py R8`, then R9, R10, R11, R12 and R13. Each writes `register<N>_<start>-<end>.jsonl`.
3. Run `python3 analyze_register8_13.py > analysis_register8_13.txt`.
4. The result is written to `REGISTER_8_13_RESULT.md`. Any departure from this file is reported as a departure.
