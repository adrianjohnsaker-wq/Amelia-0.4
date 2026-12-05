# Implementation: desire-flow v5 model, processing, and graph conditions

This document specifies every quantity needed to reproduce the registers. Source: `flow5.py` (model, parameters, runner), `flow8.py` (open and complete topologies), `flow9.py` (rewiring path), `flow10.py` (degree-matched random controls), `flow11.py` (single-swap ablation), and the pinned `Numogram.py` and `FullNumogram.py` (SHA-256 values below). Parameter values are in `config/parameters.json`. Edge lists are in `config/canonical_edges.json`, `config/open_edges.json` and `config/complete_edges.json`.

## 1. Software and pinned sources

| Item | Value |
|---|---|
| Python | 3.13.18 |
| PyTorch | 2.15.0+cu132 |
| NumPy | 2.5.3 (analysis scripts only) |
| Platform | Linux 6.18.44 x86_64, glibc 2.39 |
| `Numogram.py` | SHA-256 `2e341b4a139095518ba3e7390904ee590659923722f20dd2e741f68d8cdfdf83` |
| `FullNumogram.py` | SHA-256 `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8` |

Cross-platform reproduction has not been tested. The results depend on PyTorch's `float32` arithmetic and its `multinomial` sampler, and on the seeded generators described below.

## 2. Parameters

All values are fixed in `flow5.PARAMS` and `config/parameters.json`.

| Symbol | Value | Role |
|---|---|---|
| T | 20 000 | steps per run |
| N | 10 | zones, indexed 0–9 |
| K | 4 | zones per amalgamation |
| b₀ | −1.0 | event intercept |
| b₁ | 0.1 | event slope on intensity |
| λ | 0.02 | intensity decay per step |
| γ | 0.5 | intensity increment per event |
| ε | 0.05 | additive smoothing in all walks |
| κ | 1.0 | coupling increment per routed edge |
| lr | 0.01 | Numogram learning rate |

The event probability is p = σ(b₀ + b₁·I) = 1 / (1 + exp(−(−1.0 + 0.1·I))), where σ is the logistic function.

## 3. Desire (positive flow) per step

State: intensity I (initially 0), desire coupling matrix W_d (10×10, initially 0), processing coupling matrix W_p (10×10, initially 0), archive of produced tuples (initially empty).

For each step t = 1…T:

1. p ← σ(b₀ + b₁·I), using the current I.
2. Draw u ~ Uniform(0,1) from desire's Python generator. If u ≥ p, the event does not occur.
3. I ← (1 − λ)·I. This decay is applied every step, event or not.
4. If an event occurs:
   a. W_t ← W_d + W_p.
   b. Raw walk: s₀ is drawn uniformly from {0,…,9}. For k = 2…K, s_k is drawn with probability proportional to W_t[s_{k−1}][j] + ε over all j ∈ {0,…,9}. Desire's walk is not restricted to the topology mask.
   c. Processing (see §4) replaces the raw walk when a processing condition is active. Each routed edge a → b increments W_p[a][b] by κ, after the routed step.
   d. Viability (§5) and novelty (§5) are computed on the output.
   e. Endorsement: a pair (a, b) is drawn with probability proportional to W_t[a][b] + ε over all 100 cells. W_d[a][b] ← W_d[a][b] + 1.
   f. I ← I + γ.

Event timing and intensity depend only on desire's stream and on I. Because I is updated without reference to W_t, event times are the same across processing conditions for a given seed. The analysis verified this in each register.

## 4. Processing: Numogram tensor system

Processing is `TensorBasedNumogramSystem` from the pinned `Numogram.py`. Its initialisation, for a base with transition matrix M and mask A (the topology mask):

- `zone_tensors` ← `torch.rand((10, 3, 3))`, generator seeded with the run seed.
- `transition_tensor` ← M (float32). Off-mask entries are not used because of the mask in scoring.
- `topology_mask` ← A (float32).
- `zone_magnetism` (10×10): for each cell (o, d): 0 if A[o][d] = 0; 0.2 if A[o][d] = 1 and (o + d) mod 9 = 0; 0 if o = d; otherwise Uniform(−0.2, 0.2) from Python's `random.Random(seed)`.

Each routed step from zone `cur`:

1. Scores: s = (transition_tensor[cur] + zone_magnetism[cur] + τ_cur + c) ⊙ A[cur], then clamped at 0, where τ_cur = mean of `zone_tensors[cur]` and c is the context bias (zero when no context is supplied, as in all registers).
2. If the sum of s is zero or not finite, the probabilities are uniform (fallback). Otherwise probabilities = s / Σs.
3. The next zone is drawn with `torch.multinomial(probabilities, 1)` from the system's torch generator.
4. Learning, after the draw:
   - transition_tensor[cur][nxt] ← clamp(transition_tensor[cur][nxt] + lr, 0, 1); then row `cur` is divided by its sum (if positive).
   - zone_magnetism[cur][nxt] ← clamp(zone_magnetism[cur][nxt] + lr, −1, 1).

Processing does not write W_d. The frozen diagnostic (`orange_frozen`) disables both learning updates and is not gated.

## 5. Output, viability and novelty

- Output item: the four-zone tuple (raw or routed). Three adjacent pairs.
- **Viability (v5):** let θ be the lower median of the positive entries of W_d at production time, taken from desire's own matrix. The item is viable if W_d[a][b] ≥ θ for all three adjacent pairs. If W_d has no positive entries, θ = +∞ and the item is not viable.
- **Novelty:** the tuple has not occurred earlier in the run. The archive is updated on every event, viable or not.
- **Per-run outputs:** events, viable, novel, novel viable. nvp = novel viable / events. Viable per event = viable / events.

## 6. Graph conditions

Zone indices are the same in every condition. Self-loops are edges with i = j.

| Cell | Construction | Edge count | Self-loops |
|---|---|---|---|
| C1 canonical (`orange`) | 29 gates from `MinimalBaseNumogram.TRANSITION_MATRIX` and `TOPOLOGY_MASK`; zones 0, 1, 3, 9 have self-loops | 29 | 4 |
| C7 open (`open`) | canonical plus 21 second-order relation edges (`second_order_new_edges`), weight 0.0 | 50 | 4 |
| CC complete (`complete`) | all 100 ordered pairs; canonical weights where defined, otherwise 0.0 | 100 | 10 |
| C5 shuffled (`shuffled`) | degree-preserving double-edge swap of the 25 non-loop canonical edges. RNG `Random(seed·104729 + 3)`, 20 × 25 attempts. A swap is rejected if it creates a loop, a duplicate, or shares a source or target. Loops and weights are carried | 29 | 4 |
| Rewiring path (`rewire:β`) | the same stream as C5, with the number of attempts round(β·20·25). β = 0 is canonical, β = 1 is the shuffle | 29 | 4 |
| Single swap k (`single:k`) | the k-th accepted swap's slot pair from the same stream, applied alone to the canonical targets. Invalid if it creates a loop or a duplicate on canonical. Invalid cases are not run | 29 | 4 |
| C6 random (`random`) | 29 uniform distinct (i, j) cells, RNG `Random(seed·15485863 + 7)`, rejection until every zone has an outgoing edge; weights Uniform(0,1) | 29 | varies |
| RC, RO degree-matched | out-degree per zone of the reference (C1 or C7), self-loops kept per zone, targets uniform among distinct non-loop zones, reference weight multiset randomly reassigned. RNG `Random(seed·2750159 + 11)` for canonical, `+13` for open | matches reference | matches reference |

Desire's walks use W_d + W_p, not the topology. The processing topology enters only through the mask in §4.

## 7. Seeds, streams and reproducibility

- Desire's generator: `Random(seed·7919 + 1)`. Used for events, raw walk and endorsement.
- Processing: the torch generator and Python generator inside `TensorBasedNumogramSystem`, seeded with the run seed.
- Each (seed, condition) pair is an independent run. Runs are paired by seed across conditions.
- No warm-up is discarded. Each run starts from I = 0, W_d = W_p = 0, and an empty archive, and all T steps are counted.
- Parallel execution (`multiprocessing.Pool`) does not change results: each run is self-contained.
- Registers were run in the order and on the seed ranges recorded in `REVIEW_INDEX.md`. Consumed seeds are never reused.

## 8. What is not implemented

- Context biases (`zone_bias`) are not used in any register.
- `FullNumogram.py` is part of the runtime: `Numogram.py` imports its transition matrix, topology mask, gate list and zone data (`Numogram.py` lines 68–72, 90), so the pinned hash in §1 covers the canonical matrices.
- Persistence (`storage_dir`) is off.
