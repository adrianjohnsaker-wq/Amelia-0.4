# Amelia 0.4 durable-memory silent-day continuation

## Objective

Determine whether the 0.4 **research-port** encounter process can retain the memory created by a recorded source interaction across process termination, independently restart from that retained state, and continue for elapsed source-free time. Measure whether removing its current memory changes gate scores or choices on identical counterfactual probes. This is a functional memory test; the running Android tablet is not accessed.

## What is stored

The versioned JSON checkpoint contains every Reader attribute and the complete EncounterProcess attributes, ten zone objects, gate state, deformation tensor, governor, complete EncounterMemory events, zone strains, hysteresis, source queue, and counters. It also records the feature-bridge previous input and Warp-release state. It uses canonical JSON and a SHA-256 integrity check, refuses incompatible runtime file hashes, and writes atomically with a flush and filesystem sync. It does not use pickle. The hash detects accidental corruption; it is not an independent timestamp or signature.

The process memory here is `EncounterMemory` inside the P3.16 research port. The separate, session-local `ProcessFieldMemory.py` language module and the user's tablet memory are not being silently substituted for it.

## Bootstrap and conditions

At bootstrap only, reconstruct four readers from recorded histories:

1. **Active:** the 24 actual marine-model exchanges; verify every source-derived passage, gate and terminal against the saved trace.
2. **Active, memory erased:** clone the preceding state and replace only `EncounterMemory`. All non-memory attributes match at the start. This tests memory as a whole, not a selective deletion of just the source contribution.
3. **Archive:** the 120-frame real recording, reproducing every recorded snapshot.
4. **Archive shuffled:** the earlier audio-frame-shuffled control with the same aggregate audio sample set, also reproducing its snapshots.

The source histories are needed only at bootstrap. After that, every new process reads the preceding complete checkpoint. It does not read the source recordings or call `Reader.accept` to replay the original source. There are no fresh source inputs during the observation. The active source is a trained audio model, not a biological partner, and the archive is passive.

Each source-free step is at least 60 seconds after the previous one, for 1,440 planned steps. Six separate 10-minute chunks per hourly job each upload a full checkpoint and journal; prior completed chunks survive a later job failure. Jobs and chunks restart the process, so this is elapsed time with verified cold restarts, not an uninterrupted tablet session. The source-free equations do not use wall-clock time except to pace the steps; real waiting checks persistence and operation, not a new time-dependent decay mechanism.

## Measurements and controls

Every checkpoint retains the full past events, including admitted source events. This storage count does not by itself establish functional memory: the current memory readout uses recent events and accumulated strain and hysteresis. Record memory-bias vectors, archive-versus-shuffled separation, source-event counts, current state hashes, elapsed time and source-free transitions.

At bootstrap and the end of each ten-minute chunk, run eight **counterfactual probes on clones**, leaving the source-free readers unchanged. The eight fixed feature vectors come from a previously inspected later part of the same recording. For each probe, compare two copies of the same active state, differing only by immediate removal of the entire encounter memory. Record gate-score changes and whether chosen paths change. A gate-score change without a route change remains a subthreshold effect. This ablation tests current memory, not uniquely source-derived memory or prediction quality.

The original active-vs-erased readers also continue independently through silence; their later differences can accumulate through the intervening dynamics and should not be treated as an immediate same-state ablation. No arbitrary pass threshold is added. The matched archive pair can describe order-dependent retained differences, but one recording and a single trajectory per arm do not establish codebook P, U, I7 or an independent mind. The previously suggested 1,440-step half-life is not a fitted dose-decay model.

## Engineering validation

Before the timed run, tests require complete round-trip identity, no checkpoint aliasing, rejection of corrupt checkpoints, a pending-event queue surviving restore, no mutation from clone probes, and exact agreement between a cold-restored subprocess and a continuously held process after ten identical silent steps. The subprocess has `Reader.accept` disabled during restore, so it cannot replay the input history through that interface. Tests are run against the recorded source and active traces, with no alteration to their equations or terminal labels.
