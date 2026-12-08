# Registration 26: does the stream's novelty come through the Numogram?

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow23.py`, `run26.py` and `analyze_register26.py`. Fresh seeds are 16710–17009 (n = 300). Seeds 1–16709 were used by earlier registers. Outcome data for seeds ≥ 16710 had not been generated or viewed at the time of sealing.

Disclosure before sealing: `flow23.py` is `flow22.py` with two switches added, `walk_reads_wp` and `route_reads_wp` (both True by default). With both True and with the stream off or on, it reproduces `flow22.run_cfg` exactly on consumed seed 8100 (sequence digest, events, viable and novel-viable counts). The arms were run once on seed 8100 to confirm they execute. No outcome from that smoke test is used.

## 0. Question

Register 25 found that a stream written into the record W_p raises novel viable output per event from 0.0019 to 0.0327. The stream can enter the model by two channels:

1. **Walk channel.** Desire's walk, endorsement and event sampling read W_t = W_d + W_p. The stream changes W_t and so changes the walk. This channel exists with or without routing.
2. **Tie-break channel.** Route choice reads W_p as a tie-break among shortest gate paths. This channel exists only when routing is on.

The question is whether the stream's novelty comes through the Numogram. If the walk channel alone produces the novelty, it does not. If the novelty needs the routing channel, it does.

## 1. Model and code

- v6 routing (`SPEC_v6_ROUTING.md`), canonical gates, intensity without feedback, events identical across arms within each seed.
- Stream: as in Register 14 and 25. At each step, with probability 0.1, an arrival adds 1.0 to W_p at a uniform cell and to S_out at its origin zone. The stream's generator is `random.Random(seed·40503 + 9)`.
- Switches (`flow23.py`):
  - `walk_reads_wp = False`: W_t = W_d. The walk and endorsement ignore W_p, so the walk channel is off. Routing still reads W_p.
  - `route_reads_wp = False`: route choice uses a zero matrix in place of W_p, so the tie-break channel is off. The walk still reads W_p.
  - `proc = none`: no routing at all (the raw walk). The stream still writes W_p, and the walk reads it.

## 2. Arms

Six runs per seed, on the same seed.

- **NONE_OFF.** No routing, no stream. Raw walk.
- **NONE_STREAM.** No routing, stream on. Stream effect without the Numogram.
- **ROUTE_OFF.** Routing on, no stream.
- **ROUTE_STREAM.** Routing on, stream on, both channels on. The full model of Register 25.
- **WALK_OFF.** Routing on, stream on, walk channel off (route tie-break only).
- **TIE_OFF.** Routing on, stream on, tie-break channel off (walk only).

Paired by seed.

## 3. Primary contrasts

Four primaries on novel viable output per event, each at 98.75% two-sided (α = 0.0125), percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`, indices 62 and 9 937.

- **P1. Stream effect without the Numogram: NONE_STREAM − NONE_OFF.**
- **P2. Stream effect with routing: ROUTE_STREAM − ROUTE_OFF.**
- **P3. Walk-channel contribution inside the routed stream: ROUTE_STREAM − WALK_OFF.**
- **P4. Tie-break-channel contribution inside the routed stream: ROUTE_STREAM − TIE_OFF.**

Verdict for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise.

## 4. How the result will be read (fixed in advance)

- **If P1 DIFFERS positive**, the stream raises novelty with no routing at all. Then the stream's novelty does not come through the Numogram. Any claim that the Numogram is involved in that novelty is not supported.
- **If P1 is NOT DISTINGUISHED** and P2 DIFFERS positive, the stream's novelty needs routing. Then it does come through the Numogram, through the routing channel or through the combination.
- **P3 and P4** say which channel carries the routed effect. A channel contribution is read as positive if its interval excludes 0 in the positive direction. The two contributions are not assumed additive, and no additivity claim is made.
- **Both P1 and P2 positive** means the stream's novelty appears with and without the Numogram. The Numogram's share is then the difference of P2 from P1, read as an interaction and not separately tested.

## 5. Descriptive (not tested)

- Events per arm (expected identical within each seed in all six arms: the stream and routing do not change intensity).
- Viable per event, distinct outputs per run, mean output length, jumps per run, for each arm.
- The readback statistic (ρ between S_out and the routed record) for the routed stream arms, for comparability with Register 25.

## 6. Limits fixed in advance

- **Channel switches are not the only route to the outputs.** The stream also changes events through W_t in principle, but intensity does not depend on W_p, so events are identical. Other routes into the output (for example, the record's effect on the endorsement through W_t) are part of the walk channel by construction.
- **One stream rate and one cell distribution** (p = 0.1, uniform cells, κ = 1.0). Other rates are not tested.
- **Channel switches change the model and are not the model.** The switches are diagnostics. They answer which channel carries the effect in this model.
- **One substrate**: the v5 parameters and the v6 rule, with the stream as stated.

## 7. Run order and seal discipline

1. This file, `flow23.py`, `run26.py` and `analyze_register26.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`: `for s in 16710 16760 16810 16860 16910 16960; do python3 run26.py $s $((s+50)); done`. Each chunk has 300 rows (50 seeds × six arms). Each complete chunk is committed when it has 300 rows.
3. Join the chunks in seed order into `register26_16710-17009.jsonl` (1 800 rows).
4. Run `python3 analyze_register26.py > analysis_register26.txt`.
5. The result is written to `REGISTER_26_RESULT.md`. Any departure from this file is reported as a departure.
