# Registrations 22–25: null robustness, a second creative measure, and model variants (v6)

Status: **sealed before any run on the registered seeds.** The seal is the single commit that adds this file together with `flow22.py`, `analysis_nulls.py`, `run22.py`–`run25.py` and `analyze_register22.py`–`analyze_register25.py`. The four registrations are sealed together and are run in the order 22, 23, 24, 25, each on its own fresh seeds. Seeds 1–16409 were used by earlier registers. Outcome data for seeds ≥ 15510 had not been generated or viewed at the time of sealing.

Disclosure on consumed seeds, made before sealing: `flow22` was checked against `flow21` on seed 8100 (routed arm and walk control identical) and against `flow19` for ζ = 0.05 (event count 17 012). The connection measure of Register 23 was range-checked on consumed seed 8100 (20 routed, 22 walk, 20 uniform new pairs per run, well below the 90-pair ceiling). That check is about the measure's range and was not used to choose any threshold or direction.

Common to all four: v6 routing (`SPEC_v6_ROUTING.md`), the canonical gates unless stated, the seed as the unit, comparisons paired by seed. Each register has two primaries at 97.5% two-sided (α = 0.025), percentile bootstrap, B = 10 000, `random.Random(12345)`, indices 125 and 9 874. The seed ranges are disjoint.

## Shared control definitions

Built inside each routed run, for every event, from the same starting zone s₀ = item[0] and the same length L = len(item):

- **WALK (walk continuation, as in Register 21).** L − 1 further steps, each drawn with probability proportional to W_t[s][j] + ε over j ≠ s. W_t is as at the start of the event. Generator `random.Random(seed·15485863 + 31)`.
- **UNI (uniform unrouted, new here).** L − 1 further steps, each drawn uniformly over j ≠ s. Generator `random.Random(seed·2750159 + 47)`.

Both controls use no gates, do not write W_p, and do not consume desire's random stream. Both are length-matched per event. Viability and novelty of each control are computed with the same W_d and θ as the routed output, on a separate archive per control.

## Register 22: uniform null for the length-matched result

Question: is the Register 21 result (routing lowers novel viable output per event at matched length) specific to the walk-continuation control?

- Seeds 15510–15809 (n = 300). Arms: CANON (routed), UNI (uniform unrouted, length-matched).
- **P1. Novel viable per event, CANON − UNI.**
- **P2. Viable per event, CANON − UNI.**

Reading, fixed in advance:
- P1 DIFFERS negative: the Register 21 result holds under a uniform null. It is not specific to the walk control.
- P1 NOT DISTINGUISHED or DIFFERS positive: the Register 21 result depends on the walk control. Report which null gives which result, and make no claim beyond that.

## Register 23: a second creative measure, novel connections

Question: does routing create new connections at matched length, measured differently from novel viable outputs?

Measure, defined here: a **novel connection** is an adjacent zone pair (a, b) that occurs in a viable output and has not occurred in any earlier viable output of the same arm in the run. Novel connections per event = total novel connections in the run ÷ events. This measure counts coverage of connections and does not penalise repetition of whole tuples. It is a different creative measure from novel viable output.

- Seeds 15810–16109 (n = 300). Arms: CANON (routed), WALK (walk continuation), UNI (uniform unrouted). All length-matched per event.
- **P1. Novel connections per event, CANON − WALK.**
- **P2. Novel connections per event, CANON − UNI.**

Reading, fixed in advance:
- P1 and P2 DIFFERS positive: routing creates more new connections than a length-matched unrouted walk, under that control. Read each null separately.
- DIFFERS negative: routing creates fewer new connections than the length-matched null.
- NOT DISTINGUISHED: no difference in connection coverage at matched length under that null.
- Descriptive: the tuple measure (novel viable output per event) is reported beside these, so the two measures can be compared directly.

## Register 24: the feedback variant (v7 intensity term)

Question: does the length-matched result (Register 21) hold when routed output feeds back into intensity?

- The model is v6 with the feedback term of `SPEC_v7_FEEDBACK.md`: intensity increases by γ + ζ·G on each event, with ζ = 0.05 and G the gate traversals of that event's routes. Jumps add nothing.
- Seeds 16110–16409 (n = 300). Arms: CANON (routed, ζ = 0.05), WALK (walk continuation), UNI (uniform unrouted). The control arms are built in the same feedback run, so events are identical across the three arms within each seed.
- **P1. Novel viable per event, CANON − WALK.**
- **P2. Novel viable per event, CANON − UNI.**

Reading: as Register 21, under the feedback model. Events per run are reported descriptively, because feedback changes the event count.

## Register 25: the readback variant (stream into the record)

Question: does the record (W_p) reach the outputs, and does a stream written into it change the outputs at matched conditions? This is the readback test of §7 of the manuscript, under the corrected rule. Under v6, route choice uses W_p as a tie-break, so a stream written to W_p can reach the outputs.

- The stream is that of Register 14, with uniform cells: at each step, with probability STREAM_P = 0.1, one arrival adds KAPPA_EXT = 1.0 to W_p at a uniform cell, and to S_out at its origin zone. The stream has its own generator `random.Random(seed·40503 + 9)`. The no-stream run is identical except that no arrivals occur.
- Seeds 16410–16709 (n = 300). Each seed runs two routed runs: NOSTREAM and STREAM, on the same seed.
- **Readback statistic.** For each STREAM run, ρ = Spearman correlation across the 10 zones between the stream's origin counts S_out and the routed record R_out (gate traversals per zone). Seeds with undefined ρ are excluded and reported.
- **P1. Mean readback ρ over seeds, STREAM.** Positive lower bound: the record carries the stream into the routed output's record. If the lower bound is at most 0, the readback is not supported.
- **P2. Novel viable per event, STREAM − NOSTREAM.** Whether the stream changes the output's novelty.
- **Descriptive.** The number of seeds whose output sequence (digest) differs between NOSTREAM and STREAM (expected: all), and events per arm.

Reading, fixed in advance:
- P1 supported and P2 DIFFERS: the stream reaches the outputs and changes their novelty. The readback is supported, and the model change requested in the manuscript is met.
- P1 supported and P2 not distinguished: the stream reaches the outputs without changing their novelty.
- P1 not supported: the record does not carry the stream into the routed output at this resolution, whatever P2 shows.

## Run order and seal discipline

1. This file, `flow22.py`, `analysis_nulls.py`, the four runners and the four analysers are committed together. That commit is the seal.
2. Register 22: `python3 run22.py 15510 15810` in 50-seed chunks (`for s in 15510 15560 15610 15660 15710 15760; do python3 run22.py $s $((s+50)); done`). Rows per chunk: 100.
3. Register 23: `for s in 15810 15860 15910 15960 16010 16060; do python3 run23.py $s $((s+50)); done`. Rows per chunk: 150.
4. Register 24: `for s in 16110 16160 16210 16260 16310 16360; do python3 run24.py $s $((s+50)); done`. Rows per chunk: 150.
5. Register 25: `for s in 16410 16460 16510 16560 16610 16660; do python3 run25.py $s $((s+50)); done`. Rows per chunk: 100.
6. Each complete chunk is committed only when it has the expected row count. Completed chunks are not rerun.
7. For each register, join its chunks in seed order and run its analyser. Each result is written to `REGISTER_2x_RESULT.md`. Any departure from this file is reported as a departure.

## Limits fixed in advance

- **Each control is one construction.** WALK and UNI bracket the null space only in the sense that they are two; other unrouted nulls are not tested.
- **The connection measure counts pairs.** Adjacent pairs are the unit, not longer patterns. A measure of longer patterns is not registered.
- **Feedback is one scale** (ζ = 0.05, as Register 19), with the same limits as Register 19.
- **The readback statistic is the Register 14 statistic** (rank correlation across ten zones). It is a correlation of two vectors that both concentrate on few zones, so a high value is weak evidence on its own. P2 is the more direct test.
- **One substrate**: the v5 parameters and the v6 rule, with the variants above as stated.
