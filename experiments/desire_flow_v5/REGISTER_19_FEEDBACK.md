# Registration 19: routed output feeds back into intensity (v7)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow19.py`, `SPEC_v7_FEEDBACK.md`, `run19.py` and `analyze_register19.py`. Fresh seeds are 14610–14909 (n = 300). Seeds 1–14609 were used by earlier registers and are not used here. Outcome data for seeds ≥ 14610 had not been generated or viewed at the time of sealing.

## 0. Question

Does routed output feeding back into intensity increase desire production (events) and creative output (novel viable output), and is any such increase specific to the Numogram's gate structure?

Register 16 (v6) found that processing adds novel viable output, and Register 17 found that the arrangement contrast follows reachability. Neither tested desire production, because v6 holds events fixed across arms. This register adds the feedback term in `SPEC_v7_FEEDBACK.md` and tests it.

## 1. Model and code

- Desire, parameters, output rule (v6), viability and novelty: as in Register 16.
- Intensity: v7 (`SPEC_v7_FEEDBACK.md`): I ← I + γ + ζ·G_event on each event, where G_event is the gate traversals of that event's routes. Jumps add nothing.
- Module: `flow19.py`. ζ = 0 reproduces `flow16.py` exactly (checked on seed 8100).
- Feedback strength: ζ = 0.05, chosen by the rule in the spec (§3).
- Topology per seed: canonical gates, or `shuffled_topology(seed)` (degree-preserving shuffle, as in Register 16 SHUF).

## 2. Arms

Common to all arms: desire on; processing v6 on; output tuples of variable length.

- **ZERO.** Canonical gates, ζ = 0. The v6 baseline (identical to Register 16 CANON).
- **FB.** Canonical gates, ζ = 0.05.
- **ZSHUF.** Shuffled gates, ζ = 0.
- **FSHUF.** Shuffled gates, ζ = 0.05.

Seeds 14610–14909 (n = 300). Each seed runs all four arms. Paired by seed.

## 3. Primary contrasts

Five contrasts, each on seed-paired differences. Each is at 99% two-sided (α = 0.01 each, for five contrasts). The interval is the sorted bootstrap means at indices 50 and 9 949 (B = 10 000), percentile bootstrap over seeds, `random.Random(12345)`.

- **C1. Events per run, FB − ZERO.** Desire production under feedback. Predicted direction: positive.
- **C2. Novel viable per run, FB − ZERO.** Creative output in total. Predicted direction: positive.
- **C3. Novel viable per event, FB − ZERO.** Novelty rate. Two-sided.
- **C4. Viable per event, FB − ZERO.** Viability rate. Two-sided.
- **C5. Events per run, (FB − ZERO) − (FSHUF − ZSHUF).** Whether the event effect of feedback depends on the Numogram arrangement. Two-sided.

Decision for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise. No equivalence claim is made.

## 4. How the result will be read

- **Feedback amplifies desire production.** C1 DIFFERS positive. Then intensity feedback from routed output increases events in this model.
- **Feedback raises creative output.** C2 DIFFERS positive. C3 reported with its sign: it separates a rate effect from a volume effect (events rising with flat novelty per event gives a C2 effect without a C3 effect).
- **Feedback effect is arrangement-specific.** C5 DIFFERS (either sign). Then the event effect of feedback depends on the Numogram arrangement, not only on the number of traversals. NOT DISTINGUISHED means the effect is not shown to depend on arrangement, at this resolution.
- **Mixed.** Reported as mixed, with no claim about which contrast is responsible.

## 5. Descriptive (not tested)

- Events per arm, and whether they differ across arms (expected: FB and FSHUF differ from ZERO and ZSHUF; ZERO and ZSHUF are not identical to each other because the topology differs).
- Gate steps per run, jumps per run, runs with any jump, mean flow length, length-1 flows per run.
- Distinct outputs per run, novel viable per 1 000 steps.
- Event rate (events / 20 000) per arm, to show whether feedback approaches the T-step ceiling.

## 6. What would count against the mechanism

- If C1 is NOT DISTINGUISHED or DIFFERS negative, the feedback term does not raise desire production in this model, and the mechanism in the paper cannot rest on it.
- If C2 is positive but C3 is not distinguished, creative output rises only with the volume of events, not with novelty per event.

## 7. Limits fixed in advance

- **One feedback scale.** ζ = 0.05, chosen on the event rate of consumed seed 8100 (spec §3). No dose-response claim.
- **Event count changes.** Per-event and per-run measures move differently. Both are reported.
- **Feedback definition.** Gate traversals in each event's routes. Other definitions (zones visited, record-only, jump counts) are not tested.
- **Shuffle control.** The shuffled arrangement is degree-preserving, not reachability-matched. Register 17 found reachability can account for arrangement differences, so C5 is read with that in mind.
- **Tie-break by W_p.** Route choice uses W_p, which grows with traversals, so routes depend on run history.
- **One substrate.** Conditional on the v5 parameters, the v6 rule and the v7 intensity term.
- **No readback test.** This register does not test whether the record or a stream reaches the outputs.

## 8. Run order and seal discipline

1. This file, `SPEC_v7_FEEDBACK.md`, `flow19.py`, `run19.py` and `analyze_register19.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 14610 14660 14710 14760 14810 14860; do python3 run19.py $s $((s+50)); done`
   Completed chunks are not rerun. An incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register19_14610-14909.jsonl` (1 200 rows: 300 seeds × 4 arms).
4. Run `python3 analyze_register19.py > analysis_register19.txt`.
5. The result is written to `REGISTER_19_RESULT.md`. Any departure from this file is reported as a departure.
