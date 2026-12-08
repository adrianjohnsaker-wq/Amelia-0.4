# Registration 14: external stream read back at exits (§7, second disjunctive test)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow14.py`, `run14.py` and `analyze_register14.py`. Fresh seeds are 13110–13409. Seeds 1–13109 were used by Registers 1–13 and are not used here. Outcome data for seeds ≥ 13110 had not been generated or viewed at the time of sealing. Seed 8100 was used only for the equality check of `flow14.py` against `flow12.py` (stream off) and for a smoke test of the stream arm; no outcome from it is used.

## 0. Question

§7 names a second disjunctive test that the registers so far have not run. The model has no external input, so the question has not been asked. The question here is:

> When an external stream of input is written into the processing record, and each routed passage is read back at its final zone, does the routing outflow rank the zones in the way the stream does?

The stream is an input the model does not produce itself. The test asks whether the routed record, read back across zones, follows the stream's distribution across zones.

## 1. Model and code

- Base model: `flow5.py` (v5), parameters unchanged: T = 20 000, K = 4, ε = 0.05, b₀ = −1.0, b₁ = 0.1, λ = 0.02, γ = 0.5, κ = 1.0, processing learning rate 0.01.
- Variant module: `flow14.py`, function `run_cfg(seed, cfg)`. With the stream off it reproduces `flow12.run_cfg` exactly (checked on consumed seed 8100: sequence digest, novel-viable and viable counts all equal).
- Runner: `run14.py START END` (writes `chunk_R14_<start>-<end-1>.jsonl`). Analyser: `analyze_register14.py` (fixed here; not to be changed after data are seen).

**The stream.** At each of the T steps, before the event draw, a separate random source `stream_rng = random.Random(seed·40503 + 9)` draws u. With probability STREAM_P = 0.1 an arrival occurs; its cell is drawn uniformly from the 100 cells of the grid (a second draw from the same source). Each arrival adds KAPPA_EXT = 1.0 to W_p[i][j], the processing record.

**What the stream changes.** W_p feeds desire's walks (W_t = W_d + W_p). The stream therefore changes desire's event sequence and its outcomes. It does not share a random stream with desire or with processing. Viability reads only W_d, and the stream never writes W_d, so viability is unchanged in its definition.

**Readback.**
- Stream outflow S[z]: total KAPPA_EXT written to stream cells whose source is z.
- Routed outflow R[z]: total κ written by routed passages whose source is z (routing recorded as `single`).
- Exit counts X[z]: number of outputs whose final zone is z.
- Readback statistic ρ: Spearman correlation across the 10 zones between S and R, computed once per run.

## 2. Arms

Common to all arms: desire on; processing learning on; output tuples are four zones; the canonical gate set (`MinimalBaseNumogram`).

- `base`: no stream; routing recorded (`single`). The reference, paired by seed with the other arms.
- `stream`: stream on (STREAM_P = 0.1, KAPPA_EXT = 1.0); routing recorded (`single`). The arm under test.
- `stream_none`: stream on; routing not recorded (`none`). Consistency check: no routed outflow is written, so ρ is undefined.

Seeds 13110–13409 (n = 300 per arm). Each seed runs all three arms.

## 3. Outcomes per run

Novel viable output per event; viable output per event; events; stream arrivals; S and R by zone; X by zone; ρ.

The seed is the unit of inference. Comparisons are paired by seed.

## 4. Primary test, interval and decision rule

**Primary.** For each seed, ρ in the `stream` arm (Spearman across the 10 zones between S and R). Seeds with an undefined (nan) ρ are excluded from the mean and reported. The primary is the mean of ρ over seeds with finite values.

**Interval.** Percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`, one level, two-sided α = 0.05. The interval is the sorted bootstrap means at indices 250 and 9 749.

**Decision.**
- SUPPORTED if the lower bound > 0: routing outflow ranks the zones in the way the stream does.
- REFUTED if the upper bound < 0: routing outflow ranks the zones against the stream.
- NOT SUPPORTED otherwise.

No equivalence claim is made. A NOT SUPPORTED result is not evidence that routing ignores the stream.

## 5. Checks and descriptive readings (not tested)

- **Check, stream_none.** Routed outflow is zero in every run and ρ is undefined. This confirms that the readback depends on the routing record and not on the stream alone.
- **Check, arrivals.** Mean stream arrivals per run; expected about 2 000 (0.1 × 20 000).
- **Descriptive, stream against base.** Difference in novel viable per event and in viable per event, paired by seed, each at 95%. This measures how far the stream alters desire's event sequence and outcomes.
- **Descriptive, by zone.** Pooled S, pooled R, pooled routed outflow per unit of stream (R/S), pooled exit counts X and the exit share by zone.
- **Descriptive, readback at exits.** Per-run Spearman between stream outflow S and exit counts X across the 10 zones; mean and 95% interval over seeds with finite values.

## 6. What would count against the reading

- If the primary is NOT SUPPORTED, the readback of an external stream into routing is not shown at this resolution, and §7 must say so.
- If REFUTED, routing outflow runs against the stream. The §7 proposal would then be contradicted for this model.
- If the stream arm does not differ from base in any outcome, the stream is not reaching desire's walks at this strength, and the test does not measure readback at all. This is reported descriptively and does not change the primary verdict.

## 7. Limits fixed in advance

- **Mechanical coupling.** The stream writes W_p, and routing and desire both read W_p. ρ therefore partly reflects the walks using the stream's own couplings, and is not a pure readback of the record. The `stream_none` check does not separate the two. No null with a stream that is decoupled from W_p was registered. A SUPPORTED result must be read with this limit.
- **Uniform stream.** The stream is uniform over cells, so S is close to uniform across zones. A correlation across 10 zones with a near-uniform S is noisy. The primary tests ranking, not magnitude.
- **Exit weighting.** The exit counts weight each output by its final zone only.
- **One substrate.** Results are conditional on the v5 parameters, the canonical gate set and STREAM_P = 0.1, KAPPA_EXT = 1.0.
- **Viability.** Unchanged by definition, since it reads only W_d. It is reported descriptively.

## 8. Run order and seal discipline

1. This file, `flow14.py`, `run14.py` and `analyze_register14.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 13110 13160 13210 13260 13310 13360; do python3 run14.py $s $((s+50)); done`
   Each chunk writes `chunk_R14_<start>-<end-1>.jsonl`. Completed chunks are not rerun after an interruption. The incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register14_13110-13409.jsonl` (900 rows).
4. Run `python3 analyze_register14.py > analysis_register14.txt`.
5. The result is written to `REGISTER_14_RESULT.md`. Any departure from this file is reported as a departure.
