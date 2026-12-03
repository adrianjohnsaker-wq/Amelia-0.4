# Register 4: cost of processing (economy claim)

Registered before the run. The commit of this file is the seal. Code: `run8.py` (cells C1, C2, C5, C7, CC; unchanged), `analyze_register4.py` (committed before the run).

## Why this register exists

The economy claim is that the sparse canonical Numogram is an economical way to produce novelty: it yields more novel viable outputs per unit of processing work than the open or complete topologies. Registers 1–3 did not test cost. Without a cost measure the claim cannot stand or fall.

## Cost measure (fixed)

- The router checks the out-degree of the current zone at each routed step. `gate_evaluations` sums these checks over a run (flow8, `gate_evals += topology_mask[cur].sum()`, read-only).
- Each event routes K − 1 = 3 steps, so **cost per event = gate_evaluations / events**.
- Flow alone (C2) has zero processing cost.

## Economy measure (fixed)

- **Marginal economy** E(cell) = 1000 · [nvp(cell) − nvp(C2)] / cost(cell), per seed. It is the novel viable outputs that processing adds to the flow, per 1000 gate evaluations.
- nvp = novel viable per event, as in registers 1–3.

## Disclosure of prior observation

Register 2 (seeds 8690–8809) already ran these cells and their values were seen before this registration. On those seeds, mean E was C1 0.28, C5 0.32, C7 1.03, CC 2.60, and the per-seed SD was about 0.17 (C1), 0.16 (C5), 0.20 (C7), 0.13 (CC). Those values are the basis for the expectation below, and the register 4 run on new seeds is the test of that ordering. The expectation is not an independent prior.

## Seeds and cells

- Seeds 9210–9809 (n = 600). Outside every consumed range (through 9209).
- Cells C1, C2, C5, C7, CC, unchanged from `run8.py`, desire on.

## Primary

- Comparisons: E(C1) − E(C7) and E(C1) − E(CC).
- Statistic: mean per-seed difference. Bootstrap over seeds, 10 000 resamples, `random.Random(12345)`, two-sided 97.5% percentile CI for each comparison (Bonferroni over two).
- **Prediction (fixed):** both differences > 0 (the canonical topology is more economical than the open and complete topologies).
- **Decision rules for the economy claim:**
  1. Supported: both CIs exclude 0 with E(C1) higher.
  2. Refuted: at least one CI excludes 0 with E(C1) lower.
  3. Not resolved: otherwise.

## Descriptive (not tested)

- Total efficiency (nvp per 1000 gate evaluations, including the flow's own output) for each cell.
- Viable per event and viable per gate evaluation for each cell.
- E(C5) − E(C1), to show whether the shuffled topology is cheaper or dearer per unit of novelty than canonical.

## Sizing

- SD proxy: register 2 per-seed SDs of E for C1 (0.171) and CC (0.131), combined as independent, sqrt(0.171² + 0.131²) = 0.215 for the difference. This is an approximation; the correlation between cells on one seed would change it.
- Smallest effect of interest: 10% of E(C1) = 0.028 per 1000 gate evaluations.
- At n = 600 the standard error is 0.00878. With a 97.5% two-sided CI (z = 2.24), power at the smallest effect of interest is 0.83 (normal approximation). At n = 400 it would be about 0.64.

## Limits

- The economy measure is marginal to flow and is defined for novel viable outputs only. Viability is reported descriptively, and the claim is about novelty per cost, not about viable novelty per cost; a different measure would need its own registration.
- Gate evaluations are a proxy for processing work. They count the candidate checks the router makes, not wall-clock or energy. This register does not measure energy.
- The comparison is between fixed topologies (C1, C7, CC), not a cost-optimised design.
