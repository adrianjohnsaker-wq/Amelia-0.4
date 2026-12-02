# Topology pilot — report (v5, n = 60, seeds 8270–8329)

Registration: `TOPOLOGY_PILOT.md` (sealed at `649a7eee`; hashes in `TOPOLOGY_PILOT_SEAL.txt`). Data: `topology_pilot_8270-8329.jsonl`. Analysis: `analysis_topology_pilot.txt`.

## Gates

| Gate | Result | Pass? |
|---|---|---|
| G-A processing detectable: C1 − C2 = +188, CI [166, 209] | lower bound > 0 | pass |
| **G-B topology detectable: C1 − C5 = −16, CI [−39, +7]** | excludes 0 | **fail** |
| G-C viability informative: viable/event C1 0.526, C2 0.540 | in (0.05, 0.95) | pass |
| G-D non-degenerate: min distinct (C1) 288 | ≥ 50 | pass |

Fallbacks in processing runs: 0.

## Outcome, as registered

The registration fixes the outcome for G-B failing with the CI including zero: **H2 is reported as not resolvable at this precision, not as a null.**

Precision: the 95% CI half-width is about 23 per 10⁵ steps. The target was 20. The per-seed spread was larger than the 20-seed estimate (SD about 77 there), so the target was missed slightly. The registration did not set a tolerance for this, so the miss is reported as is.

## What the data do and do not say

- The point estimate is negative (−16), so the shuffled topology did slightly better, not the Numogram.
- The upper bound (+7) rules out a Numogram advantage of more than about +7 per 10⁵ steps at this size. It does not rule out a small advantage.
- The pilots so far, all descriptive and not pooled as inference: +38 (8100–8119, v4), +52 (8120–8139, v4 amended), −20 (8142–8161, v5), −16 (8270–8329, v5, n = 60). Each is noisy. Together they suggest the topology effect, if any, is at most a few units per 10⁵ steps.
- The processing effect is large and stable across every pilot (+185 to +347).

## Consequences for the confirmatory run

- **H2 (topology specificity) is not resolvable** under this design. The confirmatory run cannot decide it.
- H0 (flow productivity) and H1 (processing effect) are not affected by this result. G-A, G-C and G-D pass on this pilot, and the registration's G-B gate was the only failure in the v5 gate set on the earlier pilot.
- The confirmatory run is not licensed by the registration, because G-B on this pilot is the registered gate for H2, and the registration makes the whole confirmatory licence depend on all four gates. Whether to run a processing-only confirmatory (H0, H1) with H2 reported as not resolvable is an operator decision, and it would need an amendment that drops G-B from the licence.

## Status

Nothing further is run. Operator decision needed on the confirmatory run (processing-only, with H2 reported not resolvable, or stop here).
