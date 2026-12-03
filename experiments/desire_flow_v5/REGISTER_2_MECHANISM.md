# Register 2: topological mechanism of the shuffle effect

Registered before the run. The commit of this file is the seal. Code: `topo_metrics.py` (metrics computed from the exact gate sets the runs use), `flow8.py`, `run8.py`.

## Why new seeds

Register 1 used seeds 8570–8689, and its outcomes have been seen. A mechanism test on those seeds would not be fresh. Register 2 uses **new seeds 8690–8809**, with the same cells, so the metrics and outcomes are measured on fresh runs.

## Question

Does the shuffled topology's advantage over the canonical Numogram (C5 − C1) track a topological property of the shuffle, across seeds?

## Metrics (computed per topology, per seed)

- **Q** modularity (greedy, undirected, no self-loops).
- **L** mean directed shortest path length over reachable ordered pairs.
- **C** average undirected clustering (no self-loops).
- **CYC** number of directed simple cycles of length 2–4 (no self-loops).

Observed on seeds 8690–8700 (preliminary, not part of the test): C1 Q 0.19, L 2.11, C 0.44, CYC 27. C5 Q 0.17, L 2.10, C 0.53, CYC 21. The shuffle has lower modularity, the same path length, higher clustering and fewer cycles.

## Primary

- Per seed: ΔQ = Q(C5) − Q(C1) and Δnvp = novel viable per event, C5 − C1.
- **Prediction (fixed):** if modular structure traps flow, less modularity gives more novelty. So ρ(ΔQ, Δnvp) < 0.
- Spearman ρ over 120 seeds, bootstrap 95% CI over seeds (10 000 resamples, seed 12345).
- **Decision rules:**
  1. **Supported:** CI excludes 0 and ρ < 0.
  2. **Reversed:** CI excludes 0 and ρ > 0.
  3. **Not resolved:** CI includes 0.

## Secondary (Holm correction across the four metrics, including Q)

Predicted signs, fixed:
- **CYC:** ρ(ΔCYC, Δnvp) < 0. Fewer cycles, more novelty (loops trap flow).
- **L:** ρ(ΔL, Δnvp) < 0. Shorter paths, more novelty (shortcuts).
- **C:** ρ(ΔC, Δnvp) < 0. Lower clustering, more novelty (Watts–Strogatz style shortcuts).

A secondary is supported only if its Holm-adjusted CI excludes 0 in the predicted direction.

## Descriptive (not tested)

Per topology (C1, C5 averaged across seeds, C7, CC): Q, L, C, CYC, viable per event, and novel viable per event. The within-seed correlation of viability with each metric.

## Sizing

- Detect |ρ| ≥ 0.25 (a smallest effect of interest) with n = 120. The test is two-sided, α = 0.05. Power is about 0.9 at ρ = 0.25.

## Seeds and cells

- Seeds 8690–8809 (120). Outside every consumed range (through 8689).
- Cells: C1, C2, C5, C7, CC.

## Limits

- Metrics are for the gate set, not the dynamics. A correlation across seeds shows an association, not that the metric causes the novelty difference.
- The shuffle changes several things at once, so an association with one metric does not isolate it.
