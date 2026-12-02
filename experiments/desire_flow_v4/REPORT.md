# Desire as positive flow, processed by the Numogram tensor system — Report v4

Registration: `REGISTRATION.md` (sealed at commit `1e50f5b6`; hashes in `SEAL.txt`).

## Pilot (seeds 8100–8119, the first licensed run)

Pilot gate, as registered: C1 > C4 at point estimate on novel viable amalgamations per 10⁵ steps. **Passed: C1 = 1 097.8, C4 = 0.0.**

Caveat, from the registration: C4 is zero by construction (desire off, so no events and no outputs). The gate therefore passes whenever C1 is nonzero. It is not evidence about the processing effect.

Per condition (means over 20 seeds, `analysis_pilot_sealed.txt`):

| Cell | Novel viable / 10⁵ | Distinct outputs | Gates used | Viable / event |
|---|---|---|---|---|
| C1 Full | 1 097.8 | 288 | 29 | 0.993 |
| C2 Flow alone | 654.2 | 547 | 0 | 0.839 |
| C3 Numogram alone | 0.0 | 0 | 0 | n/a (no events) |
| C4 Both off | 0.0 | 0 | 0 | n/a (no events) |
| C5 Flow + shuffled | 1 060.2 | 281 | 29 | 0.993 |
| C6 Flow + random | 887.0 | 243 | 29 | 0.993 |
| D1 Flow + Numogram, learning frozen (diagnostic) | 1 087.0 | 288 | 29 | 0.993 |

Checks: event counts identical across processing conditions (yes); fallbacks in processing runs (0).

## What the pilot shows (descriptive; not inference)

- Processing over flow alone raises novel viable output (1 098 vs 654), as the registration predicted.
- Shuffled routing (1 060) is close to the Numogram (1 098). Random routing is lower (887). Topology specificity is therefore small in the pilot.
- Freezing the Numogram's learning changes little (1 087 vs 1 098), so the learned tensors contribute little to the pilot effect.
- Viability is near-saturated under processing (0.993). Output count is capped by the 29-gate topology (about 280–290 distinct outputs under processing).

These are pilot descriptives. H1–H5 are not evaluated here.

## Status

The pilot gate passes, but as noted above it is trivially satisfied. The confirmatory run on 8200–8249 is not run. Whether to run it on this basis is the operator's decision.

Debug exposure, recorded in the registration: seeds 8100–8103 were run in debugging before the seal.

## Amended pilot (seeds 8120–8139, fresh; gates per `AMENDMENT_1.md`, sealed at `771f0617`)

| Gate | Result | Pass? |
|---|---|---|
| G-A processing detectable: C1 − C2 = +347, CI [216, 480] | lower bound > 0 | **pass** |
| G-B topology detectable: C1 − C5 = +52, CI [18, 84] | excludes 0 | **pass** |
| G-C viability informative: viable/event C1 0.994, C2 0.892 | both in (0.05, 0.95) | **fail** |
| G-D output non-degenerate: min distinct (C1) 288 | ≥ 50 | pass |

Fallbacks in processing runs: 0. Data: `pilot_amended_8120-8139.jsonl`; analysis: `analysis_pilot_amended.txt`.

**Status: the confirmatory run on 8200–8249 is not licensed.** G-C failed. Under processing, flow-internal viability is nearly always satisfied, so it cannot discriminate processed outputs. The confirmatory run would not be informative about viability, and the amendment's rule is that it does not run.

Descriptive, not inference: the topology effect is small (+52 per 10⁵), and the processing effect is large. The first pilot (8100–8119) gave topology +38; both pilots put the Numogram's advantage over a shuffled topology above zero, but by a small amount.

**Operator decision needed.** The viability reference (flow-internal coupling) is the blocker. Any change to it is a new registration, not a change to this gate.
