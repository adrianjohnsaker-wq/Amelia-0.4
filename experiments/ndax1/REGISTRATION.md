# NDAX-1 Stage 1 — Numogram–Desire Causal Micro-Experiment

## Registered question

Does a positive, Deleuzian desire motor — a connection probability driven by positive flow, positive difference and affordance — coupled to an operational Numogram core, causally increase the production of viable, novel, persistent and reused amalgamations, relative to desire-off, deficit-only and random-connection controls, and does that effect depend on the arithmetic of the Numogram rather than on generic recombination?

Stage 1 is a causal micro-experiment in a simulated Amelia-style substrate. It does not test biological advantage (H4), which needs the volatile/stable ecologies of Stage 2.

## Substrate and frozen code

| File | SHA-256 |
|---|---|
| `FullNumogram.py` (reused, not modified) | `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8` |
| `experiments/ndax1/ndax1.py` (simulation) | `24ffea83b123bee632a1aace3b46f42e4c099937b6f4da2b620526c76d196a04` |
| `experiments/ndax1/test_ndax1.py` (tests, 10 pass) | `f6e4690437be8430c6f6cd7098d3402672d82d7d971d327787e5c36a501bb4b5` |
| `experiments/ndax1/analyze.py` (analysis) | `6f9337ee9d767e2e1e0544e86dae3058919281e4e04dfde1f0f9b8ab416d8d52` |

The Numogram graph is the 29-gate directed graph from `FullNumogram.py` (11 original gates plus 18 CCRU syzygy/current/cumulation gates). Gate strengths come from `FullNumogram.gate_strength`. Syzygy is `9 − z`.

## Pre-registration amendment A0 (before any confirmatory run)

A pilot on seed 1 and then seeds 1–4 (all 20 cells; `pilot/pilot_seeds1-4.jsonl`) showed that the first draft of the substrate did not function. The following changes were made before any confirmatory run. The pilot ran only to check that the code executes and to check the substrate's behaviour. No pilot result was used to choose a comparison, a threshold for inference, or a direction for any hypothesis. Pilot seeds are excluded from confirmation.

- **Composite features.** Draft: mean of primitive features. Problem: composites collapsed to the cube centre, so only 31 of ~15,000 creations were novel. Final: `feat_d = frac(Σ_p f_p[d])`, which spreads composites across the unit cube.
- **Novelty archive.** Draft: cumulative archive. Problem: min-distance novelty saturates as the archive grows. Final: sliding window of the last 500 creations.
- **Novelty threshold.** `NOVELTY_MIN = 0.15` (raw Euclidean distance in [0,1]^4).
- **Workspace eviction.** Draft: FIFO at capacity 24. Problem: composite lifetime then depended on the agent's own creation rate, so persistence was a throughput artefact (0 amalgamations under all active conditions). Final: per-step eviction hazard `h = 1/300` per composite, independent of throughput. A safety cap of 400 composites (FIFO) is recorded and should not bind (`cap_evictions` is reported).
- **Target hit radius.** Draft: 0.15 (hits near zero, so no utility signal). Pilot on seeds 1–2 gave 0 to 1 hits at 0.15 and 3 to 6 hits at 0.25. Final: `R_HIT = 0.25`. The 0.3 setting was not adopted because it saturated the targets.
- **Transfer.** Draft: unseen targets were credited only against composites created during the test phase. Problem: the trained workspace was never checked against unseen targets. Final: at the start of the test phase, retained composites are credited against the unseen targets.

These changes are recorded here so readers can see exactly what was changed and why. Any further change after sealing is an amendment and must be logged in a dated section below.

## Frozen parameters

| Parameter | Value | Meaning |
|---|---|---|
| `N_PRIM` | 12 | primitive modules, features in [0,1]^4 |
| `STEPS` | 20 000 | training steps (proposals) per run |
| `TEST_STEPS` | 2 000 | transfer test steps |
| `K_TRAIN`, `K_TEST` | 6, 6 | training targets and unseen targets |
| `R_HIT` | 0.25 | target hit radius |
| `NOVELTY_MIN`, `NOVELTY_WINDOW` | 0.15, 500 | archive novelty threshold and window |
| `VIAB_AFF` | 0.5 | viability: parent affordance ≥ 0.5 |
| `VIAB_ACT` | 0.35 | viability: composite mean activation ≥ 0.35 |
| `PERSIST_MIN` | 100 | persistence ≥ 100 steps (censored at run end) |
| `REUSE_MIN` | 2 | composite used as input to ≥ 2 accepted connections |
| `WS_HAZARD` | 1/300 | per-step eviction hazard |
| `α` | {1, 2, 4} | desire gain: low / **medium (primary)** / high |
| `β`, `γ`, `δ` | 1, 1, 2 | Numogram gain, utility gain, deficit gain |
| `θ` | 1.0 | threshold (sensitivity: 0.5, 1.5 for α = 2, true core) |
| `p0` | 0.3 | desire-off baseline connection probability |
| `p_rand` | 0.5 | random-control connection probability |
| `U_RATE` | 0.01 | task-utility EMA rate |
| Ablated `N` | 0.5 | modulation when the core is ablated |

## Definitions (resolved from the protocol)

**Clock and zones.** The Numogram event clock advances once per accepted connection. The zone is the current Numogram zone z ∈ {0,…,9}. Syzygy is `9 − z`.

**Modulation N_g.** `N(z)` is the normalised total outgoing gate strength of zone z, divided by the maximum over zones, so N ∈ [0,1].

**Routing.** On a non-ablated core, the next zone is sampled with probability proportional to the weight of each outgoing gate of the current zone. Routing uses its own RNG stream.

**Shuffled core (item 1).** Degree-preserving double-edge swap of the 29-gate directed graph (the P3.24 procedure), with each edge's weight carried along. The swap is `(a→b,w1),(c→d,w2) ↦ (a→d,w1),(c→b,w2)`, rejecting self-loops and duplicate edges. Rewire seed `seed·1000+19`, 10 rounds per edge. This preserves every zone's out-strength (and therefore the N table), out-degree and in-degree, and the weight multiset exactly. Only routing targets change, which destroys the syzygy and current arithmetic. The unit test checks these invariants.

**Ablated core.** `N = 0.5` for all zones. No routing. Zone stays at 0.

**Deficit and positive difference (item 2).** For candidate pair (i, j), with feature vectors f and activations a = mean(f):
- `flow = (a_i + a_j)/2`
- `diff = mean_d |f_i,d − f_j,d|`, positive difference
- `aff = (1 + cos(f_i, f_j))/2`, affordance
- `D_pos = (flow + diff + aff)/3`
- `deficit = 1 − flow`

These depend only on the pair's features, never on archive, viability, novelty, reuse or outcome. This removes the circularity of item 2.

**Controller.**
- desire-off: `p = p0`
- random: `p = p_rand`
- deficit-only: `p = σ(δ·deficit − θ)`
- active: `p = σ(α·D_pos + β·N(z) + γ·U − θ)`

**Utility.** `U ← (1 − U_RATE)·U + U_RATE·success`, where success is 1 if the step created a composite within `R_HIT` of a training target.

**Equal attempts (item 6).** All cells receive exactly `STEPS` proposals. Accepted connections are an outcome. Random-control acceptance is `p_rand`, not matched to the active cells. The rate-matched analysis (below) addresses this directly. The energy proxy is the number of accepted connections.

**Composites.** Each proposal draws a pair from the current entries (12 primitives plus live composites), uniformly without replacement. On acceptance, the composite's members are the union of the two members' primitive sets. Its feature is `frac(Σ_p f_p)` over members. Its viability requires `aff ≥ 0.5` and `act ≥ 0.35`. Its novelty is the minimum Euclidean distance to the last 500 creations, with `≥ 0.15`.

**Interesting amalgamation (IA).** A composite that is viable and novel at creation, has ≥ 2 primitive components, persists ≥ 100 steps, and is used as input to ≥ 2 accepted connections. Persistence is measured to eviction or run end.

**Transfer.** After training, the workspace is copied (trained). A fresh copy with primitives only (fresh) is also made. Both run a 2 000-step test against 6 unseen targets, with the same RNG seeds, zone reset to 0 and U reset to 0. Transfer gain is `hits_trained − hits_fresh`, where hits count distinct unseen targets reached.

**Numogram-time metrics.** Gate-change rate (fraction of events where the zone changes), syzygy-coupling frequency (fraction of events where `z' = 9 − z`), routing entropy (Shannon entropy of visited-zone distribution, in bits), chrono-diversity (distinct zones visited / 10).

## Conditions

18 cells in the factorial grid: {desire-off, deficit-only, random, active α ∈ {1, 2, 4}} × {true, shuffled, ablated} core. Plus two sensitivity cells: active α = 2, true core, θ ∈ {0.5, 1.5}.

Seeds: **confirmatory seeds 1000–1049 (50 per cell)**. Each seed fixes primitives, targets, unseen targets and the shuffled graph. Within a seed, all cells share the same world. The agent RNG is `seed·1000+11`, the core RNG `seed·1000+13`, the eviction RNG `seed·1000+31`, and the test RNGs `seed·1000+23/29/37`.

Total confirmatory runs: 20 cells × 50 seeds = 1 000.

## Primary outcome and tests

**Primary outcome (pre-registered):** interesting amalgamations per 10⁵ steps (`ia_per_1e5`), active α = 2 with true core versus each control with true core.

**H1 — Production.** Paired-by-seed sign-flip permutation test (10 000 permutations) on the mean difference, three comparisons, Holm-adjusted. Supported if the mean difference is positive and Holm-adjusted p < 0.05 for all three. Also reported: 95% bootstrap CI and a negative-binomial GLM (`ia_count ~ condition + seed`) with IRR and CI. The NB model stands in for the protocol's mixed-effects model, with seed as a fixed block. The mixed model is not used because the design is paired and seed-blocked.

**H2 — Numogram specificity.** Paired permutation of active true versus active shuffled at α = 2 (primary), and at α = 1, 4 (secondary, Holm-adjusted across the six tests). Supported if the true core exceeds the shuffled core at α = 2 with p < 0.05. Core-independence control: desire-off, deficit-only and random must be identical across true, shuffled and ablated cores for the same seed. This is checked in the unit tests and in `analyze.py`. A mismatch is a bug, not a result.

**H3 — Positive desire.** Paired permutation of active α = 2 versus deficit-only (true core). Supported if the active cell exceeds deficit-only with p < 0.05.

**H5 — Creative advantage (partial).** Transfer gain, active α = 2 versus each control, paired permutation. Novelty archive growth is reported descriptively.

**Dose-response.** Per-seed Spearman ρ across α ∈ {1, 2, 4} (true core, IA/1e5), with a sign-flip test on the mean ρ across seeds.

**Rate-matched secondary.** Negative-binomial GLM as in H1, with `log(accepts)` as covariate. Reported to show whether the H1 advantage survives adjustment for acceptance.

**Sensitivity.** Active α = 2, true core, θ = 0.5 and 1.5, compared with the main θ = 1.0 cell. Reported descriptively.

## Falsification (registered in advance)

- If the true core does not beat the shuffled core at α = 2 (H2), the Numogram-specific claim fails. The result is a generic recombination effect only.
- If positive desire does not beat deficit-only at α = 2 (H3), the positive-motor claim fails.
- If the active advantage over controls is not present after Holm correction (H1), the production claim fails.
- If amalgamations are not reused (reuse rate near zero), novelty is not generative and the strong claim fails.

Each verdict is reported as PASS or FAIL, with the test statistic and p-value. No post-hoc reclassification.

## Not implemented in Stage 1 (declared in advance)

- **H4 (biological advantage)** requires volatile and stable ecologies. Stage 2.
- **Mediation analysis** (D_pos + N_g → connection → amalgamation → fitness). Needs a per-event log not written in Stage 1. Stage 1b.
- **Energy cost** beyond the accepted-connection proxy. Stage 2.
- **Lesion and perturbation tests.** Stage 2.
- **Periodic environmental shifts.** Stage 2.

## Deviations from the protocol (declared)

- The protocol's "matched zone/current/gate statistics" is implemented as an exact degree-preserving rewire (item 1), which preserves out-strength and degrees exactly. This is a stronger match than marginal statistics, but it also means the N table is identical between true and shuffled. H2 tests routing structure, not modulation values.
- Random-control acceptance is fixed at `p_rand`, not matched to active acceptance. The rate-matched GLM addresses this.
- The mixed-effects model is replaced by a NB GLM with seed fixed effects, which is equivalent for this balanced paired design.

## Sealing

This file is committed before any confirmatory run. Its SHA-256 is written to `SEALED_REGISTRATION_SHA.txt`. Confirmatory runs use seeds 1000–1049 and write to `results/runs.jsonl`.
