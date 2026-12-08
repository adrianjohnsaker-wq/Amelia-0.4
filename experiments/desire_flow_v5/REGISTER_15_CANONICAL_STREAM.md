# Registration 15: canonical-gate stream and outer exit set (§5.17, §7)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow15.py`, `run15.py` and `analyze_register15.py`. Fresh seeds are 13410–13709. Seeds 1–13409 were used by Registers 1–14 and are not used here. Outcome data for seeds ≥ 13410 had not been generated or viewed at the time of sealing. Seed 8100 was used only for the equality checks of `flow15.py` against `flow14.py` and for a smoke test; no outcome from it is used.

This register changes three variables from Register 14, in response to its result: where the stream falls, the set of exits read back, and a ratio between them. Register 14 (uniform stream, exits not restricted) is not changed and stays as reported.

## 0. Question

Register 14 found that routing outflow does not rank zones as a uniform external stream does. Two things could account for that: the uniform stream gives the ranking nothing to follow, and the exits are not read against any particular region. Register 15 tests a stream placed on the canonical gates and asks whether the outputs that end in the outer zones carry the stream's outer share, beyond what the record-free baseline gives.

## 1. Model and code

- Base model: `flow5.py` (v5). Parameters unchanged: T = 20 000, K = 4, ε = 0.05, b₀ = −1.0, b₁ = 0.1, λ = 0.02, γ = 0.5, κ = 1.0, processing learning rate 0.01.
- Variant module: `flow15.py`. With the stream off it reproduces `flow14` exactly; with the uniform stream it reproduces `flow14` exactly. Both were checked on consumed seed 8100 before sealing.
- Runner: `run15.py START END` (writes `chunk_R15_<start>-<end-1>.jsonl`). Analyser: `analyze_register15.py` (fixed here; not to be changed after data are seen).

**The stream (canonical-weighted).** At each of the T steps, before the event draw, a separate random source `stream_rng = random.Random(seed·40503 + 9)` draws u. With probability STREAM_P = 0.1 an arrival occurs. Its cell is one of the 29 canonical gates (`flow5._orange_edges`, self-loops included), drawn with probability proportional to that gate's canonical weight w. Each arrival adds KAPPA_EXT = 1.0 to W_p at that gate. The stream writes W_p, which desire's walks read, so it changes desire's event sequence. Viability reads only W_d and is unchanged.

**The designated exit set.** OUTER = {0, 3, 6, 9}, the outer zones, fixed in advance.

**Readback quantities.** Per run:
- Stream outflow by zone S[z], with S_outer = Σ S over OUTER and S_total = Σ S.
- Routed outflow by zone R[z] (routing recorded as `single`).
- Exit counts by final zone X[z], with X_outer = Σ X over OUTER and X_total = Σ X.
- ρ: Spearman correlation across the 10 zones between S and R.
- Q = (X_outer / X_total) / (S_outer / S_total): the outer exit share over the outer stream share. Q = 1 means the outer exit share is proportional to the outer stream share. Undefined (nan) if any total is zero.

## 2. Arms

Common to all arms: desire on; processing learning on; output tuples are four zones; the canonical gate set.

- `base`: no stream; routing recorded (`single`). Reference, paired by seed.
- `stream`: canonical-weighted stream; routing recorded (`single`). The arm under test.
- `stream_none`: canonical-weighted stream; routing not recorded (`none`). The record-free baseline. The stream still writes W_p and so still affects desire's walks, and no routed κ is written, so the contrast with `stream` isolates the contribution of the routing record to the outer-exit ratio.

Seeds 13410–13709 (n = 300 per arm). Each seed runs all three arms.

## 3. Primary tests

Two primaries, each at 97.5% (α = 0.025). Each test is therefore stricter than Register 14's single primary at 95%.

**Primary A: readback of the stream into routing.** Per seed, ρ in the `stream` arm. Seeds with undefined ρ are excluded and reported. Mean over seeds with finite values.
- SUPPORTED if the lower bound > 0: routing outflow ranks the zones as the canonical-weighted stream does.
- REFUTED if the upper bound < 0.
- NOT SUPPORTED otherwise.

**Primary B: outer-exit ratio above the record-free baseline.** Per seed, Q(stream) − Q(stream_none), paired. Seeds with an undefined Q in either arm are excluded and reported. Mean over seeds.
- SUPPORTED if the lower bound > 0: the outer exit share, relative to the outer stream share, is higher when routing is recorded than when it is not.
- REFUTED if the upper bound < 0.
- NOT SUPPORTED otherwise.

**Interval.** Percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`, two-sided α = 0.025 per primary. The interval is the sorted bootstrap means at indices 125 and 9 874.

No equivalence claim is made. A NOT SUPPORTED result is not evidence of no readback.

## 4. Checks and descriptive readings (not tested)

- **Check, stream_none.** No routed outflow, and ρ undefined, in every run.
- **Check, arrivals.** Mean stream arrivals per run; expected about 2 000.
- **Check, events.** Number of runs in which the stream and base event counts differ. Expected zero, since the event draw depends only on intensity.
- **Descriptive, Q against 1.** Mean Q(stream) and Q(stream_none) with 97.5% intervals, to show whether the outer exit share exceeds the outer stream share without any contrast.
- **Descriptive, stream against base.** Difference in novel viable per event and in viable per event, paired by seed, each at 97.5%.
- **Descriptive, by zone.** Pooled S, R, R/S, X, the exit share and the stream share by zone.

## 5. What would count against the reading

- If Primary A is NOT SUPPORTED, routing does not follow the canonical-weighted stream either, and the Register 14 result does not depend on the uniform placement of the stream.
- If Primary B is NOT SUPPORTED, routing does not raise the outer exit share relative to the stream's own outer share. Any Q above 1 in the stream arm then comes from the walk structure, which the record-free baseline also has.
- A Q above 1 in `stream_none` and in `stream` alike is the walk structure, not readback, and is reported as such in §4.

## 6. Limits fixed in advance

- **Mechanical coupling.** The stream writes W_p, which desire and routing read. Primary A partly reflects the walks, as in Register 14. The stream_none arm controls for the record, not for the stream's effect on the walks, so Primary B is also a contrast of record against no record, with the stream's walk effect present in both arms.
- **Exit set and weights.** OUTER is fixed as {0, 3, 6, 9}. The canonical weights set the stream's placement; another weighting (uniform over the 29 gates) is not tested here.
- **Exit weighting.** The exits count each output by its final zone only.
- **One substrate.** Conditional on the v5 parameters, the canonical gate set, STREAM_P = 0.1 and KAPPA_EXT = 1.0.

## 7. Run order and seal discipline

1. This file, `flow15.py`, `run15.py` and `analyze_register15.py` are committed together. That commit is the seal.
2. Run in six 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 13410 13460 13510 13560 13610 13660; do python3 run15.py $s $((s+50)); done`
   Completed chunks are not rerun after an interruption; the incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register15_13410-13709.jsonl` (900 rows).
4. Run `python3 analyze_register15.py > analysis_register15.txt`.
5. The result is written to `REGISTER_15_RESULT.md`. Any departure from this file is reported as a departure.
