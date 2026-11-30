# GOAL-RESPONSE-3T: registration (30 November 2026)

Registered as a document before any sealed block is run. It becomes a sealed registration only after the RFC 3161 seal over this file, the code and the fitted constants (not yet made). After sealing, any change is a new study. This study reads `DESIGN.md` (version 1) as amended by `GR3_AMENDMENTS.md`; where they differ, this document governs.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the 0.4 Numogram, reading only its own field and path, predicts the next response of a partner of a different kind (a gap-junction tissue, not a Numogram), and reads that partner's private stance, with prediction and reading resting on exchange rather than on a shared structure. Core aim: whether the assemblage can become an interface through which unfamiliar patterns acquire enough organisation to be encountered and read as possible other minds.
- **A null would mean:** no difference the study can see between the live tissue and the delayed, shuffled, uncued, yoked and content-scrambled partners in what the field reader gains from the stance, with the size it could have seen stated. A void result (failed validity) is reported as void.
- **Compute:** a few seconds per block on one runner. No provider call, no database, no secret in the registered run.

## 2. Frozen constants

| Constant | Value | Source |
|---|---|---|
| Interface A | 0.4 tensor Numogram, dimension 3, commit `60bc57d`, unchanged | GR2 |
| κ_A (exit bias from the partner's response) | 0.35 | GR2 |
| Steps per episode | 24 | GR2 |
| Tissue noise, per substep (primary) | **0.05** | Operator's answer, 30 November |
| Tissue noise, per substep (secondary arm) | 0.35 (v1 value; a declared arm, not a replacement) | Operator's answer |
| Tissue strength (injection current S) | **0.42** | Fitted on fresh seeds 300000 to 300149, at noise 0.05, to the GR2 development mean (0.0674); fitted mean 0.0677 (attend 0.0755, complement 0.0747, avoid 0.0529) |
| Tissue dynamics | 10 cells, ring with second-neighbour links, conductances from seed; substeps K = 8, DT = 0.1, leak to resting pattern E; homeostatic drift E ← E + 0.05(V − E) after each step | `calib_tissue.py` |
| Tissue response | the most depolarised cell (argmax V) after the step | |
| Stances and cue effect | attend: +S on cell z; complement: +S on cell 9 − z; avoid: −S on cell z; indifferent: none | |
| Block | 12 episodes, three of each stance, shuffled by operating-system randomness, committed by SHA-256 before any cue | GR2 protocol |
| Interface seeds | 64,000,000 + 10,000·block + 100·i (mirror +50, noise +70) | new; moved from 63,000,000 before sealing (see section 12) |
| Tissue seed | interface seed + 1 | |
| Start zone | Time-Circuit {1, 2, 4, 5, 7, 8}, by `random.Random(seed)` | GR2 |
| Blocks | 1 to 4 primary (48 episodes); block 5 switch (hazard 0.08), reported apart | |
| Warp | absorbing (primary); re-seating in a Time-Circuit zone (secondary arm) | GR2 |

Development seeds (5000 to 9000 range, 300000 range for the fit) are not used in any registered block.

## 3. The loop

For steps 1 to 24: the interface's current zone z is the cue; the tissue's response (its most depolarised cell) is the partner's zone; the interface receives an exit bias of +0.35 toward that zone and moves. Partner responses are cell indices 0 to 9, read as zones.

## 4. Arms (per case, same seeds)

L live; C circle control (interface rebuilt each step, tissue live); U uncued tissue (no cue); Y yoked (the next case's live responses); D delayed (responses delayed by 6 steps, first six from U); S shuffled in time; W content-scrambled (responses permuted within windows of six); N no signal (interface given no cue). Per block: twelve mirror episodes (cue = the interface's most visited zone over its last 24 steps, ties to the lowest) and twelve noise episodes (uniform zone), which carry no stance.

## 5. Validity (void, not null)

- **V1.** Determinism and provenance: seeds and history give the same path; code pinned by hash.
- **V2 (exact intervention on the response).** Same state and noise, cue vs no cue. The share of steps in which the response changes must exceed zero for each cued stance. Reported per stance. *Not* summed voltage change, which is invariant to the driven cell (see amendments).
- **V3 (goal-bearing, paired, noise-matched).** Network and cue sequence fixed per seed. Real: mean divergence between two stances' response sequences (same noise). Null: divergence of one stance under two independent noise draws. Paired by episode; 2,000 bootstrap resamples; goal-bearing if the interval for (real minus null) lies above zero. Checked at both noise settings; the primary result voids if V3 fails at 0.05.
- **V4.** The information between the tissue's response and the interface's next zone is above its circular-shift surrogates.
- **V5.** Isolation: whitelisted decoder input, no source symbol, commitments verified, decisions sealed before each reveal (the GR2 protocol).
- **S0** (structure-only reader on the live stream against the same stream shuffled in time: the live stream's loss must be below) and **Z** (the mirror's information above every shift; the noise's not) as in GR2.

## 6. Measures (descriptive, with controls)

As GR2 section 3: next-response bits per step for the field reader, habit, uniform, structure-only, symbols and virtual readers, and the field reader on every control arm; stance accuracy (chance 0.25) and the contrasts with yoked and no signal; two-way gain on each arm's own stream (field and symbols readers) and its contrasts with delayed, shuffled, uncued, yoked, content-scrambled and no signal; the pooled information measure; the spiral; first passage into the Warp; the share of steps in which the partner's zone is an exit of the interface's zone; the lemur layer (descriptive, never a gate); the switch block. Every estimate carries a 95% episode-cluster bootstrap interval (20,000 resamples, seed 20261130). Words: "a difference the study can see", or "no difference the study can see, and it could have seen one of at least [half-width]".

**Detectability, stated before the run.** The fitted strength matches the GR2 development effect; the registered run's half-widths are computed from the training episodes (seeds 300000 to 300149) before the run and printed in the result.

## 7. Codes

Cap I5, built other (GR2's rule). Void (V) if V1 to V5, S0 or Z fails on the primary arm. Otherwise I4 if the live two-way gain of the field reader exceeds the delayed, shuffled and uncued partners with the interval's lower end above zero in all three; I5 if it also exceeds the content-scrambled partner on the same terms; I0 otherwise. A code names a relation inside the simulation only.

## 8. Language layer (separate stage, not part of this registration's result)

The matched linguistic comparison of GR2 (identical wording from the reader's choice, precommitted order, at most 36 calls per block, no retries, stop on the first provider error, blind review) is run after the sealed result, and only on the operator's word. Model identifier: to be set from the provider's model list when the key check passes. The key check passed nothing as of 30 November 11:34 UTC.

## 9. Not built yet, and what this means

The sealed pipeline (the tissue as a separate process, the Actions workflow, the seal over the files, the trigger files) is not yet written. This document registers the design, constants and rules. It does not, by itself, produce any result, and nothing in this file has been run as a study.

## 10. Not claimed

That the tissue is a mind; that its response is a goal in any sense beyond the stance defined here; that a lemur is an entity; anything about the Outside. Every code reads "built other".

## 11. Amendments made before registration (for the record)

1. V2 redefined (share of steps changed, not summed |dV|), because the summed value is invariant to the driven cell.
2. V3 redefined (paired, noise-matched null), because the first null measured network variation.
3. Tissue noise is a declared parameter: 0.05 primary, 0.35 secondary, after v1's 0.35 failed V3. The choice of 0.05 was made after seeing V3 at 0.35, on development seeds; it is declared here, and the registered run uses only fresh seeds.
4. Strength 0.42 fitted on fresh training seeds, not the development seeds used for the first calibration (0.3 to 0.6 at noise 0.35 and 0.05).

## 12. Amendments made before sealing (for the record)

5. **Test seeds moved from 63,000,000 to 64,000,000.** A local smoke run of blocks 1 to 5 and the analysis was executed on the 63,000,000 seeds before sealing, so those seeds are no longer unseen. The local outputs were not committed and are not a result. Their numbers are not used in this registration.
6. **Start state of the tissue** (not specified in version 1): the resting pattern E plus 1.0 at the start cell, the start cell drawn from the Time-Circuit by the same rule as the interface's start.
7. **Training grid for the reader's floor extended** from (0.0 to 0.3) to (0.0 to 1.2), because the best value on training episodes was the grid's top (0.3). The fitted value is 0.8 (interior); 1.2 is worse. Fit on training seeds 91,000,000 onward, never on test seeds.
8. **The readers are GR2's, unchanged.** The field reader's model of its partner is the Numogram cue model that GR2 used. For a tissue partner this is the familiar-form reader. The acquisition readers of design version 1 (R-acquire and R-mix, with the core-aim contrast "R-mix minus R-familiar") are NOT part of this registered run. Any reading of acquired organisation from this run is therefore limited: the run can show what the Numogram's own structure predicts about the tissue and what stance reading adds on that structure, not what the interface learns from exchange. Adding R-acquire is a further amendment, to be registered before sealing if wanted.
9. **Re-seating (secondary arm) applies to the interface only**, since the tissue has no Warp.
10. **The virtual ceiling** (the tissue's next-response distribution) is estimated from 512 noise draws on a copy of the state, not computed analytically.
11. **The decoders' calibration keeps κ_B = 1.0** as a constant of the Numogram cue model, as in GR2. For the tissue it does not describe the partner's strength; the tissue's strength is 0.42 (section 2).
12. **The language layer is not part of this registration** and remains blocked until a working provider key is in the repository secret.
