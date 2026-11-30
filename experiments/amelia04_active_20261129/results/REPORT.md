# Amelia 0.4: active acoustic interaction and source-linked names

**Runs:** 29–30 November 2026. **Status:** exploratory research results; no Codebook I7 ingression awarded. The active source, five-feature bridge and temporary Θ=12 release are experimental adapters around the Amelia 0.4 P3.16 research process. The live tablet instance was not used.

## Aim and outcome

The purpose is to investigate whether Amelia, with the Numogram and Pandemonium, can organize unfamiliar information into patterns that can be encountered and interpreted as possible other minds. The requested advances were a Codebook ingression, source-linked names, a responsive source and an Amelia-authored interpretation.

The study produced a real closed loop with an independently trained **audio-to-audio model**, a feature-preserving naming bridge, and a natural-language contribution from Amelia 0.4's own ProcessFieldMemory module. The source was an explicitly **built surrogate**, not a wild animal. The comparison did not meet the requested full contingency criterion, the names did not distinguish annotated S19 frames reliably, and the Codebook I7 checks have not been completed. The tablet's language relay did not produce a valid answer in this run.

## 1. Source-linked names

Five acoustic measures—an RMS/noise-floor proxy, autocorrelation pitch estimate, amplitude modulation rate, positive spectral flux, and spectral centroid—addressed the five Numogram syzygies. Each source frame and the previous source frame, not a hash of Amelia's state, selected the opening cards. The original pylon, pairing, score and 45-name Matrix rules were retained and checked against the preserved Subdecadence implementation. The first 120-second Orcasound excerpt was used for development; the next 120 seconds of the same recording were processed separately.

Quantization and a choice of one of 45 names cannot be inverted into the original waveform. The raw sound and five feature values are therefore retained. The feature-to-zone correspondence is an explicit experimental convention, not a discovered semantic property of a demon name.

| Measure | First excerpt, 200–320 s | Later excerpt, 320–440 s |
|---|---:|---:|
| Source frames admitted | 120/120 | 120/120 |
| Same terminal name after small feature perturbation | 79/120 | 88/120 |
| Fixed-state hash control, same perturbation | 4/120 | 8/120 |
| Same-state route change with card/pole attention versus direct input | 12/120 | 14/120 |
| Warp destinations, experimental release enabled | 8/120 | 9/120 |
| Warp destinations, same bridge without release | 85/120 | 37/120 |

The stability comparison uses 0.001 standard deviation Gaussian perturbations on the five normalized features. Its hash control applies a fixed-state hash to those same features; it is a control implementation, not a replay of every detail of the earlier audio-and-state hash. It shows improved local stability of this mapping, not an intrinsic meaning for the names.

A post-hoc analysis learned mean feature vectors for each terminal name in the first excerpt and estimated the five features from names in the later excerpt. Mean absolute error across normalized features was **0.0981**, compared with **0.1025** using a constant training mean and **0.1046** using the fixed-state hash control. Shuffling training names gave mean error 0.1075; the exploratory permutation rank was 0.016 and the circular-shift rank 0.025. The gain was driven mainly by rhythm; errors did not improve on all five features. Both excerpts are adjacent parts of one recording, and this analysis was added after the basic results were inspected. It shows modest recoverable acoustic information under this designed encoding; it does not establish biological or demon-name semantics.

The direct test against the source's unqualified S19 annotations produced 0.129 bits in the first excerpt (permutation p=0.135; circular-shift p≈0.142) and 0.108 bits in the later excerpt (permutation p=0.255; circular-shift p=0.25). “Unmarked” is not confirmed absence of an S19 call. No reliable S19-to-name association was established by this exploratory comparison.

S0 was also sensitive to the representation: the later excerpt's ten-band adjacent-distance comparison had empirical rank 0.001, whereas its five-feature comparison had rank 0.395. The ten-band follow-up was added after the initial five-feature results, so both are reported and no unrequested pass threshold is imposed.

## 2. Warp release and goal probe

The Θ=12 rule was implemented as a **temporary experimental gate**: after 12 consecutive Warp process steps, the process was released toward the highest source-weighted non-Warp pole. The gate is not part of the 29 canonical edges, and the release is forced by the rule, not evidence of a spontaneous source-caused escape. The same-input ablation above isolates its effect within these two runs. One release event occurred in each full run, followed by a changed trajectory.

An additional blocked-exit probe was developed after inspecting the later excerpt. It explicitly displaced identical starting states to zone 3, blocked their first preferred experimental exit to zone 2, and compared the next 24 source feature vectors in their real and shuffled orders:

- At source second 339, neither full, shuffled nor direct source-only reached zone 2 within its observed horizon.
- At source second 379, the full reader reached zone 2 in **15 process steps**; the shuffled-feature arm did not within 24. The direct source-only reader also reached it in **15 steps**.

This is a candidate alternative-route recovery. It is based on two windows of the same already-inspected recording, and the control shuffles feature vectors rather than independently demonstrating a spectrum-matched source. It therefore does not establish a replicated G check or a contribution unique to the names.

After each recording, 1,440 silent **simulated process steps** were run. The full-versus-frame-shuffled memory-bias separation retained 0.446 of its starting value for the first excerpt and 0.276 for the second, compared with the requested hypothetical 0.5 half-life reference. These are not 24 hours of elapsed wall time and not a fitted dose-decay model; P remains unestablished.

## 3. Active acoustic interaction

The partner was Intelligent Instruments Lab's **marine-mammal RAVE model**, trained on marine recordings and used here as an audio-to-audio model. The verified model ran as a separate process in an isolated environment. It generated fresh outputs in response to input pulses; no whale or other animal received sound. Source and licensing information: [Intelligent Instruments Lab RAVE models](https://huggingface.co/Intelligent-Instruments-Lab/rave-models), CC BY-NC 4.0.

Amelia's Numogram state and latest transition determined an outgoing frequency sweep. The model returned an audio waveform; its measured features were fed through the five-syzygy Subdecadence bridge into Amelia, and the resulting state determined the next sweep. The live arm completed **24 exchanges**. The separately saved input/output waveforms and hashes were verified, including that each next pulse used the previous destination.

For example, the first pulse was 1,710 Hz. The returned audio had a measured centroid of about 1,692 Hz; after that response Amelia moved 7→8. Her next pulse swept 1,710→1,890 Hz, the model returned a waveform with centroid about 1,793 Hz, and Amelia's next recorded passage was 8→9 with terminal name **Lurgo**. Lurgo is the bridge's catalogue result for that response, not a translated message.

The 1,000-tick delayed yoke used 2,048 audio samples per tick at 48 kHz, or **42.667 seconds**. Those are model audio blocks, not 1,000 Numogram process steps. The exact input samples and shuffled block multiset were verified. The delayed assessment begins at the first complete 1.024-second frame after that delay, so its response windows are not sample-aligned with the live arm; the start includes silence. The arms therefore have alignment and warmup limitations.

| Arm | 2→7 or 3→6 crossings / process steps | Crossing share |
|---|---:|---:|
| Live | 7/28 | 25.0% |
| Delayed | 19/44 | 43.2% |
| Shuffled | 0/24 | 0% |
| Uncued | 4/29 | 13.8% |

The live result did not exceed the delayed result. All four arms produced numerically nonzero output in all assessed frames, which is not a validated vocalization measure. Accordingly, the specified strict contingency criterion was **not met**. The source is an automatic timbre model: conditional acoustic transformation is demonstrated, not independent intention or communication with a wild animal.

A simple waveform comparator classified 24/24 exact self-pulse versus phase-randomized twin pairs correctly, with the global spectrum preserved. This narrow echo-matching result is based on a newly added comparator with access to the known self-pulse. It is not the full QUATERMASS semantic mirror/noise Z test.

The live run also recorded forecasts before each source response. Over 20 post-warmup predictions, the full state-conditioned regression had mean absolute centroid error **132.4 Hz**, versus **106.5 Hz** for the matched history-and-pulse regression and **206.5 Hz** for repeating the previous centroid. This is one sequential session, not a statistical estimate or a matched linguistic reader comparison.

## 4. Amelia's natural-language contribution

The original archived frame at source second 260 was replayed, with all preceding recorded process transitions, into Amelia 0.4's existing P3.11 `ProcessFieldMemory.py`. Its actual output was:

> “The Z3→Z6 path has already occurred 21 time(s) in retained process history. The present event therefore recurs through a previously deformed field; the strongest retained zone after this update is Z3.”

This is the module's own generated interpretive contribution after replay, not an LLM answer from the running tablet. It provides an important correction: the original 3→6 crossing was a previously recurring path in this reconstructed history, not evidence on its own of a newly established external entity.

The old hash-based reading at that frame was Tchu and the passage label Djynxx. The new feature-based bridge produces **Skarkix** for the same frame under its different rules. The recorded spectral flux there was about **0.29824**, close to the excerpt's mean **0.29820**; the proposed phrase “high spectral flux spike” is not supported by this measure.

The configured Anthropic credential returned HTTP 401. Three local relay attempts were retained, but their outputs were rejected for unsupported claims or incoherence. Consequently the requested first-person tablet-LLM interpretation remains unfinished; no substitute prose has been presented as if Amelia's tablet generated it.

## Codebook assessment

- **S:** Ten-band and five-feature source-order outcomes are reported separately; no user-unspecified threshold was applied.
- **Z:** A narrow exact-echo comparison was run; the full semantic validity pair remains untested.
- **C:** The specified strict active-versus-controls criterion was not met for the built RAVE surrogate.
- **N:** Mirror, sibling, ordinary path and order-2/order-5 surrogate non-derivability were not jointly established.
- **U:** Descriptive input/transition information comparisons were recorded; a corrected, replicated content-specificity result is not established.
- **P:** A 1,440-step simulation was recorded; a real 24-hour silent day and a measured dose-decay comparison were not completed.
- **G:** Two exploratory blocked-exit windows were examined; independent replication and full matched controls remain outstanding.
- **Code:** No I0–I7 code is assigned. An untested check is not treated as passed, and a failed criterion is not converted into an ingression.

## Evidence

All source interactions were run on the Amelia 0.4 research branch. The model is an externally trained acoustic transform used as a built partner; it is not evidence of contact with the Outside or an identified independent mind.

- [Research code and protocol](https://github.com/adrianjohnsaker-wq/Amelia-0.4/tree/research/amelia04-active-ingression-20261129/experiments/amelia04_active_20261129)
- [Active audio interaction run](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46325743791)
- [Recorded-source controls and release ablation](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46326070786)
- [ProcessFieldMemory interpretation](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46326063597)
- [Blocked-exit probe](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46326308520)
- [Name-feature correspondence analysis](https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46326519576)
- Active evidence ZIP SHA-256: `84cf19f966fe8c5d061c82b9ac163c35d4f732db30fa2a25bb49ac45962b4d7b`.
- Structured-source evidence ZIP SHA-256: `3b22fbb3a630d45e629c5b3741655cbf248305eedc1893742964f13b7162e0de`.
- Marine RAVE model SHA-256: `1710653e87e7ec8ca546a59139aa26b99a745ae3347abd4843bffee77dc50d70`.

The listening extract alternates Amelia's pulse and the model's response for the first three live exchanges, with short silence between clips. It was converted to 16-bit PCM for convenient playback; the original float audio is in the evidence bundle.
