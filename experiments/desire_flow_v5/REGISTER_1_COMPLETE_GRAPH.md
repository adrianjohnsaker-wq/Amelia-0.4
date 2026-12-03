# Register 1: complete-graph control (necessity of constraint)

Registered before the run. The commit of this file is the seal. Code: `flow8.py`, `run8.py` (flow7 plus the complete-graph condition and a gate-evaluation counter; orange results verified unchanged on seed 8200).

## Disclosure before sealing

On consumed seed 8200, a sanity run of the complete graph gave 1 024 novel viable amalgamations, against about 200 for the open topology on typical seeds. That single run is recorded here and is not part of the test. Seed 8200 is excluded from the test. The test below uses new seeds only, and its outcome does not depend on that run.

## Question

The registered finding is that any processing beats flow alone, and that novelty rises with fan-out on the tested ladder (orange → intermediate → open). Does the open topology (50 edges, out-degree 2–8) lie at the peak of fan-out, or does a complete graph (100 edges, out-degree 10) beat it?

## Topologies

- **Orange (C1):** 29 edges, unchanged.
- **Open (C7):** orange plus 21 second-order relation edges, weight 0.0 (as registered in `TOPOLOGY_OPEN_TEST.md`).
- **Complete (CC):** all 100 directed zone pairs, self-loops included. Orange weights kept on orange edges; all other edges weight 0.0.
- **Flow alone (C2)** and **shuffled (C5)** are included as references, unchanged.

## Cells and seeds

- Cells: C1, C2, C5, C7, CC, all with desire on, live learning.
- Seeds: **8570–8689** (120 contiguous). Outside every consumed range (through 8569).

## Sizing

- Per-seed SD of the paired open − orange difference in exact novel viable per event: 0.00222, from the open-topology test (seeds 8390–8449). Used as the proxy SD.
- Target 95% CI half-width ≤ 0.0004 per event (10% of the orange rate). **n = 120** (from 119).

## Primary contrast and decision rules (fixed)

- **H1 (primary):** CC − C7, paired by seed, exact novel viable per event. Bootstrap 95% CI over seeds, 10 000 resamples, seed 12345.
  1. **Complete beats open** (CI above 0): the sparse-constraint claim is out. Novelty keeps rising past the open level.
  2. **Open beats complete** (CI below 0): the peak of fan-out lies between orange and complete. Reported as an interior peak; the open level is the best tested.
  3. **Equivalent** (CI within ±0.0004): novelty plateaus at the open level.
  4. **Inconclusive:** otherwise.
- **Secondary:** CC − C1 (complete against orange), same rules. This checks whether constraint is necessary at all: a complete graph below orange would mean the Numogram's structure is better than none.
- Descriptive: viable per event, distinct outputs, gate evaluations per routed step, and routing entropy for each cell.

## What this does not establish

- Novelty counts exact tuples. The coarse measures from the balance test are not repeated here.
- A result on fan-out does not establish the mechanism. That is for register 2.
