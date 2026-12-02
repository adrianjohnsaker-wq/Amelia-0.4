# Desire as positive flow; the Numogram creates couplings — Report v3

Registration: `REGISTRATION.md` (sealed; hashes in `SEAL.txt`, commit `aeee7f52`).
Sealed pilot: seeds 9141–9160, `pilot_sealed.jsonl`, `analysis_pilot_sealed.txt`.

## Outcome: confirmatory run not performed

Gate G3 failed on the sealed pilot. The registration says a failed gate stops the confirmatory run and returns the design to the operator. That is what happened.

| Gate | Result | Pass? |
|---|---|---|
| G1 processing changes viability (Full − flow, viable/event) | +0.153, CI [+0.091, +0.224] | pass |
| G2 topology changes novelty (Full − shuffled, novel/event) | −0.015, CI [−0.023, −0.007] | pass (detectable, reversed) |
| G3 viable fractions in (0.05, 0.95) | flow 0.82; **Full 0.974** | **FAIL** |
| G4 non-degenerate outputs (min distinct ≥ 50) | 4 752 | pass |
| G5 non-degenerate flow (min events ≥ 1 000) | 12 517 | pass |

G3 failed because viability saturates under Full: the Numogram's couplings are endorsed by desire almost immediately, so almost every output is viable.

## Descriptive results (pilot; not inference)

Per event, averaged over seeds:

| Condition | Viable | Novel | Novel and viable | Distinct outputs | Edges written |
|---|---|---|---|---|---|
| Flow alone | 0.821 | 0.040 | 0.0098 | 522 | 0 |
| Full (Numogram) | 0.974 | 0.372 | 0.348 | 4 806 | 100 |
| Flow + shuffled | 0.975 | 0.387 | 0.363 | 5 000 | 100 |
| Flow + random | 0.976 | 0.399 | 0.375 | 5 155 | 100 |

1. **Processing that creates couplings has a very large effect on the flow.** Novel viable output per event goes from 0.010 to about 0.35.
2. **The effect does not come from the Numogram's topology.** Shuffled and random processing match or exceed Full. H2 and H3 are reversed in the pilot.
3. **The mechanism is saturation.** Routing through the Numogram's kernel writes couplings across all 100 pairs within a few hundred events. Desire then endorses them, the viable fraction goes to about 0.97, and the graph is dense. Any kernel that visits every transition does the same. The kernel is a softmax over all ten zones, which is why it is dense. The sparse syzygy links that `_build_syzygy_matrix` defines (`(0,9), (1,6), (2,8), (3,7), (4,5)`) are not what the kernel uses.

## Why the topology can't show up here

With processing writing couplings across the full graph, the outputs are determined by which pairs exist, and all 100 exist for every kernel. The topology's structure is buried under saturation. The instrument (G2) does detect a difference, but the difference is reversed, and it is small relative to the processing effect. The v3 design cannot tell the Numogram's topology from any dense routing.

## Options for the operator

These are not decided here. Any of them needs a new registration written before a pilot.

1. **Close v3 as a null on topology.** Processing that creates couplings has a large effect, but the Numogram's topology adds nothing over random or shuffled routing in this design.
2. **Re-register with a sparse Numogram kernel.** Use only the syzygy links defined in the repository's `_build_syzygy_matrix`, so processing writes a sparse set of couplings and the topology can matter. This is a change to the processing construct and needs its own gates. The saturation fix is the obvious next step, but it must be pre-registered and not tuned to pass G3.
3. **Change the viability reference or cap the coupling growth.** This changes the claim about viability, and it should be registered as such.

My recommendation is option 2. It keeps the claim, tests the one structural feature the repository actually specifies, and attacks the saturation the pilot identified, without tuning any gate.

## Status of the aim

The aim, that desire and the Numogram together give better creative output, is not supported in this design. Processing that writes couplings does raise novel viable output a great deal over flow alone. But random and shuffled processing do the same, so the gain is not attributable to the Numogram.
