# Desire flow with Numogram processing — Report v5

Registration: `REGISTRATION.md` (sealed at `6b98b023`; hashes in `SEAL.txt`).

## Pilot (fresh seeds 8142–8161; gates G-A to G-D)

| Gate | Result | Pass? |
|---|---|---|
| G-A processing detectable: C1 − C2 = +185 per 10⁵, CI [152, 218] | lower bound > 0 | pass |
| G-B topology detectable: C1 − C5 = −20 per 10⁵, CI [−52, +14] | excludes 0 | **fail** |
| G-C viability informative: viable/event C1 0.515, C2 0.516 | both in (0.05, 0.95) | pass |
| G-D non-degenerate: min distinct (C1) 288 | ≥ 50 | pass |

Fallbacks in processing runs: 0. Data: `pilot_v5_8142-8161.jsonl`; analysis: `analysis_pilot_v5.txt`.

**Status: the confirmatory run on 8200–8249 is not licensed.** G-B failed.

## What the pilots show about the topology

The Numogram's advantage over a shuffled topology (C1 − C5, per 10⁵ steps) has now been measured three times:

| Pilot | Viability | C1 − C5 | CI |
|---|---|---|---|
| 8100–8119 (v4 sealed pilot) | v4 | +38 | not computed as a gate |
| 8120–8139 (v4 amended pilot) | v4 | +52 | [18, 84] |
| 8142–8161 (v5 pilot) | v5 | −20 | [−52, +14] |

The effect is small relative to the processing effect (about +185 to +347) and its sign is not stable across seed sets. At 20 seeds, the instrument cannot resolve it. Whether a topology effect exists is therefore not determined by these pilots. The honest reading is that the Numogram's specific topology adds little over a shuffled one in this model, and a confirmatory run would need to be powered for an effect of that size.

## What is established

- Processing adds novel viable amalgamations to the flow alone. The effect is large and robust across all three pilots (C1 − C2 positive in every pilot).
- The v5 viability criterion is informative: it no longer saturates (viable fraction about 0.52 for both conditions), so the v4 failure of G-C is resolved.

## What is not established

- Whether the Numogram's topology, as opposed to processing in general, contributes to novelty. G-B failed, so H2 is not tested.
- Confirmatory evidence for H0–H5. None was run.

## Operator decision

Options, none of them run:
1. Accept G-B as the result: the topology does not resolve at this pilot size, and close the topology question as not detectable in this model.
2. Register a larger topology pilot, with its size and gate fixed in advance, and no change to G-B's threshold.
3. Run the confirmatory on 8200–8249 anyway as a processing-only test (H1, H0). This would need an amendment that drops G-B from the confirmatory licence, and it must be recorded as such.

My recommendation is option 3, with H2 explicitly marked untested. The processing effect is the robust part, and the topology question should not be forced at this size.
