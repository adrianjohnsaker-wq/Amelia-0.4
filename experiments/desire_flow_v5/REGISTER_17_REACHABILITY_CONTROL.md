# Registration 17: reachability control for the arrangement contrast (v6)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow16.py` (with the reachability-matched arm), `run17.py` and `analyze_register17.py`. Fresh seeds are 14010–14309. Seeds 1–14009 were used by earlier registers and are not used here. Outcome data for seeds ≥ 14010 had not been generated or viewed at the time of sealing.

## 0. Why this register exists

Register 16 (v6 baseline) found that the shuffled gate set gives more novel viable output and less viable output than the canonical gate set (C3 and C4). But the canonical gates leave 16 of 90 ordered zone pairs unreachable, so canonical routes take non-gated jumps in every run (68 per run), while the shuffled gates almost never do (0.06 per run). The Register 16 contrasts therefore compare arrangements that differ in reachability as well as in arrangement.

This register adds a control that matches reachability: a shuffle whose reachable pairs are exactly the canonical reachable pairs. If the arrangement difference survives, it is not explained by reachability alone. If it disappears, reachability accounts for it.

## 1. Model and code

- Desire, parameters, output rule (v6, `SPEC_v6_ROUTING.md`), viability, novelty: as in Register 16.
- Module: `flow16.py`. The new arm `reach_matched` is built by `reach_matched_edges(seed)`:
  - Start from the canonical non-loop gates, with their weights.
  - Repeat up to 2 000 times: pick two gates (a, b, w₁) and (c, d, w₂) at random; replace them with (a, d, w₁) and (c, b, w₂). Reject the swap if it would create a self-loop or a duplicate gate.
  - Accept the swap only if the set of reachable ordered pairs is exactly the canonical set (74 of 90).
  - Degrees are preserved in every accepted state. Self-loops are carried unchanged.
  - Deterministic per seed: `random.Random(seed·104729 + 11)`.
- Checked before sealing: the canonical arm is unchanged (seed 8100: viable 12 284, novel viable 51, distinct 203, gate steps 38 962, jumps 108); the matched construction is deterministic; on consumed seeds 8100–8102 it accepts about 440–500 swaps and leaves exactly 16 unreachable pairs with the degree sequence unchanged.

## 2. Arms

Common to all arms: desire on; processing v6 on; output tuples of variable length.

- **CANON.** Canonical gates, as in Register 16.
- **SHUF.** Degree-preserving shuffle as in Register 16 (`flow5.shuffled_edges`). It connects every zone pair (no unreachable pairs).
- **SHUFR.** Reachability-matched shuffle (above). Unreachable pairs: 16, as in CANON.

Seeds 14010–14309 (n = 300). Each seed runs all three arms. Paired by seed.

## 3. Primary tests

Four contrasts on seed-paired differences, each at 98.75% (α = 0.0125 two-sided). The interval is the sorted bootstrap means at indices 62 and 9 937, percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`.

- **C5.** Novel viable per event, SHUFR − CANON. The arrangement effect with reachability matched.
- **C6.** Viable per event, SHUFR − CANON. The same, for viability.
- **C7.** Novel viable per event, SHUFR − SHUF. Whether the reachability-matched shuffle differs from the connected shuffle.
- **C8.** Viable per event, SHUFR − SHUF. The same, for viability.

Decision for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise. No equivalence claim is made.

## 4. How the result will be read

- **Arrangement survives reachability control.** C5 DIFFERS positive and C6 DIFFERS negative, in the same direction as Register 16's C3 and C4. The canonical arrangement's viability advantage over a shuffle is then not explained by reachability alone.
- **Reachability accounts for it.** C5 and C6 are NOT DISTINGUISHED from zero. The Register 16 contrasts are then mainly a difference in reachability.
- **Mixed.** One of C5 and C6 DIFFERS and the other does not. Reported as mixed; no claim about which feature is responsible.
- C7 and C8 show how far the connected shuffle and the matched shuffle differ, separately from CANON. They do not by themselves say which feature matters.

## 5. Descriptive (not tested)

- Events per arm, and whether they are identical across arms (expected: yes).
- Unreachable ordered pairs per arm (expected: 16 for CANON and SHUFR, 0 for SHUF) and whether SHUFR's count equals CANON's in every run.
- Jumps per run, runs with any jump, mean flow length and length-1 flows per arm.
- Distinct outputs per run and novel viable per 1 000 steps per arm.

## 6. Limits fixed in advance

- **Matched reachability is one construction.** The control keeps the canonical reachable set exactly. Other reachability-matched shuffles are not tested.
- **Degree and reachability are both controlled, but nothing else is.** The matched shuffle keeps degrees and self-loops but may differ from the canonical arrangement in path lengths, which affect the shortest-path routes. Path-length effects are not separated from arrangement.
- **Tie-break by W_p.** Route choice uses W_p, as in Register 16.
- **Variable length.** Outputs have variable length. Length-1 flows are counted in §5.
- **One substrate.** Conditional on the v5 parameters and the v6 rule as specified.
- **No readback test.** This register does not test whether the record or a stream reaches the outputs.

## 7. Run order and seal discipline

1. This file, `flow16.py`, `run17.py` and `analyze_register17.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 14010 14060 14110 14160 14210 14260; do python3 run17.py $s $((s+50)); done`
   Completed chunks are not rerun. An incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register17_14010-14309.jsonl` (900 rows).
4. Run `python3 analyze_register17.py > analysis_register17.txt`.
5. The result is written to `REGISTER_17_RESULT.md`. Any departure from this file is reported as a departure.
