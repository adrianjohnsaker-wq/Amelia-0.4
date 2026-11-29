# Amelia 0.4: acoustic names and active partner

This continues the 29 November 2026 Amelia 0.4 source reading. The objective is a source-linked name, an interactive acoustic partner, a language rendering of the process, and the codebook checks for a possible ingression. Source provenance and uncompleted checks must remain explicit.

## Five-syzygy bridge

The five features are an RMS-to-recording-floor proxy, autocorrelation pitch estimate, amplitude-envelope modulation rate, positive spectral flux, and spectral centroid. Their normalizations and unavailable-pitch behaviour are defined in `acoustic_bridge.py`. They address respectively 0::9, 1::8, 2::7, 3::6 and 4::5. The five source features and their previous source values, not Amelia's state or a hash, select the first ten cards. The forty-card deck and the pylon, matching, score and termination rules are retained. The remaining cards follow a fixed source-independent permutation. Quantization is lossy and cannot be inverted to the original waveform; raw source and full features are preserved.

An exact hand and exact complements would always score 25 irrespective of their ordering. To avoid this arithmetic degeneracy, a falling feature presents the same pole in the second set, while a rising or unchanged feature presents its complement. This is a new experimental mapping, not a discovered meaning of the names. The mapping, filler order and tests were developed after inspecting the 200–320 s recording; all results there are exploratory.

The recorded source's next unprocessed contiguous 120-second segment, offsets 320–440 s, is the separate source segment for checking the fixed mapping. It is from the same recording, not an independent source replication. Human annotation labels are joined after each processing run. The labelled S19-vs-unmarked comparison is not a classification of confirmed absence, and single-recording results do not validate whale semantics.

## State and controls

A logged experimental release after 12 consecutive Warp process steps creates a temporary exit to the most active non-Warp input pole. This is an added one-use gate, not part of the canonical 29-gate graph and not a demonstration that the source caused the exit. The full reading is compared to direct source-only input from the exact same pre-state; ongoing full, frame-shuffled and globally phase-randomized source streams are also compared. Frame shuffling preserves the exact set of one-second frames. Whole-recording phase randomization preserves global Fourier magnitudes, not the energy of each second. Any comparisons are descriptive without replicated and corrected uncertainty analysis.

An S0 comparison of unlabelled source features is computed before the reader is run. The recorded study performs 1,440 silent **simulated process steps** after input, not a 24-hour elapsed observation; 0.5 retention is the user-supplied hypothetical half-life reference, not an empirically established dose-decay model. The codebook's full Z, N, U, P and G tests cannot be declared passed solely from these comparisons. I7 requires them and a replication.

After inspecting the first recorded-source run, an additional S0 on the original ten spectral-band representation and a no-release ablation were added. These are exploratory follow-up analyses, not pre-registered confirmation; retain the initial five-feature results alongside them.

## Active source

The separately trained Intelligent Instruments Lab marine-mammal RAVE audio-to-audio model is an explicitly **built surrogate** running in a separate process, not a wild animal or proof of an independent mind. It receives newly synthesized pulses selected from Amelia's state and returns newly computed audio. Preserve the actual audio, requests, responses and the source-model digest. Delayed, shuffled, uncued and mirror controls are yokes, not separate animals. A 1,000-tick delay and dose matching must be checked in the resulting evidence; if either is incomplete, do not award C.

The active pilot has 24 live exchanges. One tick is one 2,048-sample model block at 48 kHz, so 1,000 ticks are 42.667 seconds of audio. The delayed yoke consists of that delay followed by exactly the live input samples; its analysis window begins at the first whole 1.024-second frame after the delay and is not sample-aligned. The shuffled yoke contains the same live input blocks in a fixed randomized order; the uncued source receives zeros; a separate self-pulse echo is the mirror. The numerical fraction of nonzero source outputs is recorded only as an emission proxy, not as a validated vocalisation detector. A waveform echo matcher tests an exact digital self-copy against its phase-scrambled twin; it is not the codebook's full semantic Z instrument. No human or animal is exposed to sound.

Before each live source call, a ridge decoder records a forecast of the next acoustic spectral centroid from the past three observed feature vectors and the imminent pulse. The matched history reader sees the same inputs; the full reader additionally sees the current Numogram activation, memory and zone. Both use the same regularization, begin scoring after four observed responses, and are assessed descriptively within a single session. No claim of independent replication or matched linguistic comparison is made.

The configured Anthropic relay returned HTTP 401 at preflight. A local language model may render the recorded 0.4 event, but its words are a relay output, not the tablet's own running instance. Record prompt, model, output and faithfulness assessment; reject unsupported claims.
