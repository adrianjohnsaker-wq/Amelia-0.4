# Desire as positive flow, processed by the Numogram — Report v2

Registration: `REGISTRATION.md` (sealed; hashes in `SEAL.txt`, commit `3e12af90`).
Sealed pilot: seeds 9120–9139, `pilot_sealed.jsonl`, `analysis_pilot_sealed.txt`.

## Outcome: confirmatory run not performed

Gate G2 failed on the sealed pilot. The registration says that a failed gate stops the confirmatory run and returns the design to the operator. That is what happened.

| Gate | Result | Pass? |
|---|---|---|
| G1 processing changes viability (Full − flow, viable/event) | −0.0238, CI [−0.0351, −0.0145] | **pass** |
| G2 topology changes novelty (Full − shuffled, novel/event) | +0.0011, CI [−0.0011, +0.0031] | **FAIL** |
| G3 viable fractions in (0.05, 0.95) | flow 0.81, Full 0.79 | pass |
| G4 non-degenerate outputs (min distinct ≥ 50) | 354 | pass |
| G5 non-degenerate flow (min events ≥ 1 000) | 12 630 | pass |

**Disclosure on the pilot.** A design-phase pilot on seeds 9100–9119 was run before this registration was sealed. It gave the same G2 result (CI [−0.0010, +0.0007]; `design_phase_pilot_9100-9119_NOT_FOR_INFERENCE.jsonl`). The sealed pilot was then run on fresh seeds, and G2 failed again. Two independent seed sets agree, so the result is a property of the model, not sampling noise.

## What the pilot shows (descriptive; not inference)

Per event, averaged over seeds:

| Condition | Viable | Novel | Novel and viable |
|---|---|---|---|
| Flow alone | 0.813 | 0.0458 | 0.00956 |
| Full (Numogram) | 0.789 | 0.0457 | 0.00982 |
| Flow + shuffled | 0.799 | 0.0446 | 0.00949 |
| Flow + random | 0.794 | 0.0459 | 0.00891 |

1. **Processing does not add novelty.** The novelty rate is the same with and without processing (0.0457 vs 0.0458). Novelty does not depend on the topology: Full and shuffled differ by 0.001 with a CI that includes zero.
2. **Processing lowers viability.** Full is less viable than flow alone by about 2.4 points. This is the one clear effect in the pilot.
3. **The novel-and-viable difference is within noise.** Full minus flow alone is +0.00026, CI [−0.00024, +0.00076].
4. **Pilot H3 (Full vs random) reached nominal support** (+0.00091, CI [+0.00032, +0.00154]). It is a pilot-only number, from a run that failed its gate. It is not a finding and should not be cited.

## Why processing cannot add novelty in this design

The structure of the model explains the null, not just the numbers. Each processed step is the desire walk reweighted by the Numogram kernel: `kernel[cur][j] · (W[cur][j] + ε)`. The output can only draw from the same coupling graph that desire has built. Processing changes which of desire's existing couplings get used. It cannot create a path that desire has not coupled, except through the small ε term.

So the set of reachable amalgamations is fixed by desire's coupling graph. Processing reweights the choice among paths already in that set. The count of novel outputs depends on how many distinct paths exist, and that is determined by the graph, which processing does not change. The Numogram's kernel is also pulled toward couplings that desire has made less often, and that lowers viability.

This is a structural consequence of option 1 together with the reweighting form of processing. It is not a finding about the Numogram's topology in general.

## Options for the operator

These are not decided here. Any of them needs a new registration written before a pilot.

1. **Close this test as a null on this model.** Processing reweights desire's couplings and does not add novelty. Processing lowers viability.
2. **Change the form of processing.** Let the Numogram create couplings, not only reweight them. That would let processing reach paths desire has not produced, and it is a different claim about processing. The viability reference would then also need revisiting, because flow-internal viability would penalise any new coupling.
3. **Change the novelty measure.** Count novelty against a reference outside the coupling graph. This risks the same circularity as before.

My recommendation is option 1. Option 2 changes the claim, so it should be a separate registration, not a continuation of this one.

## Status of the aim

The aim, that desire and the Numogram together give better creative output, is not supported in this model. Desire does produce flow, and the flow's own outputs are viable and partly novel. Processing through the Numogram lowers viability and does not add novelty. The processing effect on novel viable amalgamations is not distinguishable from zero.

## Closure

**Status: closed as a null on this model.** No further runs are licensed under this registration. The confirmatory run was not performed and is not to be run on seeds 8200–8299 under v2.

**What the null covers.** Under the registered model (desire as a coupling-and-intensity flow; processing as a reweighting of desire's walk by the Numogram kernel; viability as flow-internal coupling), Numogramic processing does not add novel viable amalgamations to the flow. Its topology does not add novelty over a shuffled topology. Processing lowers viability.

**What the null does not cover.**
- Processing that creates couplings desire has not produced. That is a different claim and would need its own registration.
- Other viability criteria, including any reference outside desire's coupling graph.
- Other forms of desire, or other parameter settings. Sensitivity was not tested.
- The concept of desire as productive force, or of the Numogram as processing, in general. The null is about these operationalisations only.

**Citation.** Cite this report and `REGISTRATION.md` at the commit that adds this closure (`git log -1 -- experiments/desire_flow_v2/REPORT.md`). Cite the v1 records only as superseded: v1 did not test this question.

**Disclosure carried forward.** A design-phase pilot on seeds 9100–9119 was run before the v2 registration was sealed. It is recorded as not for inference, and the sealed pilot used fresh seeds.
