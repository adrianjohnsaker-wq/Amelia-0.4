# Results: Registrations 22–25 (null robustness, a second measure, and model variants, v6)

Registration: `REGISTER_22_25_NULLS_AND_VARIANTS.md`, sealed at commit `bc8dc6e9`. Four registrations, each on its own fresh seeds (300 seeds each), run in order 22, 23, 24, 25. Analysers `analyze_register22.py`–`analyze_register25.py`, run unchanged. Outputs `analysis_register22.txt`–`analysis_register25.txt`. Joined data `register22_…` to `register25_…jsonl`.

## Provenance and departures

- **Runs.** Each register: six 50-seed chunks through its sealed runner, under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. No chunk was rerun. Each chunk was committed only when complete (24 chunks, all committed).
- **One seal, four registrations.** The four registrations were sealed in one commit, as stated in the registration, each with its own seeds, primaries, runner and analyser.
- **No registered test was changed.** No seed was excluded.
- **Disclosed before sealing:** `flow22` was checked against `flow21` and `flow19` on consumed seed 8100. The connection measure's range was checked on the same seed. A stream-arm smoke test on the same seed ran but printed nothing that was used.

## Register 22: uniform null for the length-matched result

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable per event, CANON − UNI | −0.000342 | [−0.000412, −0.000269] | DIFFERS (negative) |
| P2. Viable per event, CANON − UNI | +0.893429 | [+0.885453, +0.900833] | DIFFERS (positive) |

**Reading, as fixed in advance:** P1 DIFFERS negative, so the Register 21 result holds under a uniform unrouted null.

**Caveat that the registered rule does not capture.** The uniform null almost never produces a viable output: its viable output is 0.0053 per event, against 0.899 for routing. Its novel viable output is therefore computed on a very small set of viable outputs, almost all of them novel (6 115 distinct per run). P2 shows the viability gap directly. P1 is a comparison of novelty among rare viable outputs and cannot be read as the same kind of comparison as Register 21's walk control, where both arms are about 90% viable. The result is registered and reported, and it is weaker evidence than its verdict suggests.

## Register 23: novel connections per event

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel connections per event, CANON − WALK | −0.000073 | [−0.000084, −0.000061] | DIFFERS (negative) |
| P2. Novel connections per event, CANON − UNI | +0.000061 | [+0.000051, +0.000072] | DIFFERS (positive) |

**Reading, as fixed in advance.** Routing creates fewer new connections than the length-matched walk (P1 negative), and more than the uniform null (P2 positive). The verdict depends on the null: under the walk control, routing does not add connection coverage, and under the uniform null it does. The magnitudes are small: about 0.0012 new connections per event, about 16 per run, so differences of 0.00006 to 0.00007 are about 5% of the rate.

Descriptively, the tuple measure ranks the arms as in Register 21: novel viable output per event is 0.00192 for routing, 0.00314 for the walk and 0.00219 for the uniform null.

## Register 24: feedback variant (ζ = 0.05)

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable per event, CANON − WALK | −0.001035 | [−0.001109, −0.000962] | DIFFERS (negative) |
| P2. Novel viable per event, CANON − UNI | −0.000385 | [−0.000438, −0.000329] | DIFFERS (negative) |

**Reading, as fixed in advance.** Under the feedback model, routing lowers novel viable output per event against both length-matched nulls. The Register 21 result holds under feedback. Events are identical across the three arms within each seed (17 017 per run on average), as expected, since feedback is in the intensity and the controls share the run. The feedback raises the event count by about 31% against the no-feedback model, and it does not change the sign of the length-matched result.

The uniform null again has very few viable outputs (0.0054 per event against 0.905 for routing), so P2 carries the same caveat as Register 22.

## Register 25: readback variant (stream into the record)

| Primary | Statistic | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Readback ρ over seeds (STREAM) | −0.0009 | [−0.0443, +0.0424] | NOT SUPPORTED (lower bound not above 0) |
| P2. Novel viable per event, STREAM − NOSTREAM | +0.030774 | [+0.030331, +0.031217] | DIFFERS (positive) |

Descriptive: the output sequence differs between STREAM and NOSTREAM in 300 of 300 seeds. Events are identical across the two arms (12 949 per run), as expected: intensity does not depend on the record.

| Arm | Viable per event | Novel viable per event | Distinct outputs per run | Mean length |
|---|---|---|---|---|
| NOSTREAM | 0.89918 | 0.00193 | 140.1 | 4.0066 |
| STREAM | 0.96243 | 0.03270 | 670.7 | 4.1064 |

**Reading, as fixed in advance.**

- **P1 not supported.** The record does not carry the stream's origin distribution into the routed record across zones, at this resolution. This is the readback test in the Register 14 sense, and it fails.
- **P2 DIFFERS positive, and large.** The stream raises novel viable output per event about seventeenfold (0.0019 to 0.0327), raises viability (0.90 to 0.96), and raises distinct outputs from 140 to 671 per run. The stream reaches the outputs and changes them.

**What P2 does and does not show.** The stream enters through two routes, not one. It writes W_p, which routing reads as a tie-break, and W_t = W_d + W_p, which desire's walk also reads. The registration did not separate the two. P2 is therefore an effect of the stream on the whole model, not on routing. The Numogram's gates are not shown to be involved in it.

## What the four registrations establish

1. **Null robustness (22).** The routing-lowers-novelty result holds against a uniform unrouted null. The uniform null is not a comparable control on viability, so the result under it is weaker evidence.
2. **A second measure (23).** Against the walk control, routing does not add new connections (negative). Against the uniform null it adds a few (positive). The measure does not support a routing gain.
3. **Feedback variant (24).** With feedback, routing still lowers novel viable output per event at matched length, against both nulls.
4. **Readback variant (25).** The record does not track the stream's origins across zones (readback not supported). A stream written to the record raises novelty and viability sharply, through the model as a whole.

## Limits

- Each null is one construction. The uniform null's viability is near zero, so the length-matched comparisons against it are not comparable on viability.
- The connection measure counts adjacent pairs. Longer patterns are not measured.
- The feedback variant is one scale (ζ = 0.05).
- The readback statistic is rank correlation across ten zones, which is weak evidence when both vectors concentrate on few zones. P2 is the more direct test, and it does not isolate routing.
- One substrate: v5 parameters, v6 rule, with the variants as stated.
