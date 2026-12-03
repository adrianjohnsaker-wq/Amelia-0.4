# Registration: opening the Numogram's gates (option 2), v5 processing

Registered before any run. The commit of this file is the seal. Everything in v5 is unchanged (desire model, viability criterion, novelty definition, pinned Numogram sources). The code added is `flow6.py` (= `flow5.py` plus one condition) and `run6.py`.

## Question

Does processing through more open gates, with the same Numogram relations kept, produce more novel viable amalgamations per event than the sealed orange topology?

Hypothesis (stated from the operator's note that the entropy of Numogram processing is too low): opening the topology raises novelty per event.

## Topologies

- **Orange (sealed):** the 29 open gates of `MinimalBaseNumogram`. Out-degree 1–4 per zone (mean 3.1).
- **Open:** orange plus 21 edges that are **relations of relations**: the three Numogram functions in `FullNumogram.py` (syzygy, current, gate) composed with each other, z → f(g(z)) for all pairs (f, g), excluding edges already in orange. Derived with no free parameter. Out-degree 2–8 per zone (mean 5.2).
- **Weight of added edges:** 0.0. They are reached through the learned tensors and magnetism only. This is a stated choice; the original orange weights are kept unchanged.
- The orange topology already contains all 24 first-order relation edges. That is why the open level is defined by second-order relations.

## Sanity check (not a seed of the test)

`orange` and `orange_rebuilt` (orange rebuilt through `make_base`) give identical results on seed 8200 (novel viable 68 and 68). The base-rebuilding path is therefore equivalent to the sealed orange system. Seed 8200 is consumed and was used only for this check.

## Conditions

- **C1 Full (orange)** and **C7 Open**, both with desire on, live learning.
- **C2 Flow alone** (desire on, no processing), descriptive reference.

## Sizing

- Per-seed SD of paired differences in novel viable per event: **0.00154**. This is the SD of C1 − C5 from the confirmatory run (seeds 8200–8249), used as a proxy because the open-topology SD is not yet known. Disclosed as a proxy.
- Full-processing rate per event: 0.00400. **SESOI:** ±0.0004 per event (10%).
- **Fixed n = 60**: n = ⌈(1.96 · 0.00154 / 0.0004)²⌉ = 57, rounded up.

## Seeds

**8390–8449** (60 contiguous seeds). Outside every consumed range (8100–8139, 8140–8161, 8200–8249, 8250–8269, 8270–8329, 8330–8389). Seed 8200 is used for the sanity check only.

## Primary contrast and decision rules (fixed)

- **H-open:** C7 − C1, paired by seed, novel viable per event. Bootstrap 95% CI over seeds (10 000 resamples, seed 12345).
- 1. **Supported:** CI excludes 0 and lies above 0 (opening raises novelty).
- 2. **Reversed:** CI excludes 0 and lies below 0.
- 3. **Equivalent at SESOI:** CI lies within (−0.0004, +0.0004).
- 4. **Inconclusive:** otherwise.

## Descriptive (not tested)

Per-event means for C1, C2, C7; C7 − C2 (processing effect under the open topology); routing concentration under each topology (conditional entropy and gates used), using the same measure as `routing_entropy_conditional.py`.

## Limits

- Adding edges changes the processing's structure, not only its balance. A supported result shows that the open topology does better, not which feature of it does.
- The viability criterion favours flow alone (`REGISTRATION.md`); a result against processing is therefore not a result against the Numogram's relational structure.
