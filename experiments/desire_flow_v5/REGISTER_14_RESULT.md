# Result: Registration 14 (external stream read back at exits, §7)

**Status: pending model correction. Not in the manuscript.** The model builds its outputs from the routing walk only, so the stream cannot reach the outputs (see `REGISTER_15_RESULT.md`, Validity check). This result is not evidence about readback.

Registration: `REGISTER_14_EXTERNAL_STREAM.md`, sealed at commit `4c4c0e67`. Fresh seeds 13110–13409 (n = 300 per arm, 900 runs). Analyser: `analyze_register14.py`, run unchanged. Output: `analysis_register14.txt`. Joined data: `register14_13110-13409.jsonl` (900 rows, seed order).

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run14.py START END`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 150 rows (50 seeds × three arms). Chunks: `chunk_R14_13110-13159.jsonl` … `chunk_R14_13360-13409.jsonl`.
- **No interruption.** No chunk was rerun, and the container was not restarted during the run.
- **Commits during the run.** The committed chunks were complete (150 rows) when committed. The final chunk was committed only after it finished, and the join and analysis followed.
- **No registered test was changed.** Every decision rule, interval level and index is as sealed. No seed in the range was excluded: all 300 ρ values were finite.

## Checks

- **Stream off reproduces the flow model.** Checked before sealing on consumed seed 8100 (sequence digest, novel-viable and viable counts equal to `flow12`).
- **stream_none.** No routed outflow in any of the 300 runs, and ρ undefined in all 300. The readback depends on the routing record, as designed.
- **Stream arrivals.** Mean 1 994.8 per run against an expected 2 000 (0.1 × 20 000). Consistent with the design.
- **Event count.** Identical across the three arms (mean 12 967.9 events per run). The event draw depends only on intensity, not on the walks, so the stream does not change how many events occur.
- **Distinct outputs.** 288 in every run of all three arms. This matches the canonical value of 288 in §5.8, the tuple ceiling the canonical arrangement reaches. Every run here reached it. I have not checked independently that 288 is the full reachable set.

## Registered result

### Primary: readback of the stream into routing

| Arm | Statistic | Mean ρ | 95% interval | Seeds with finite ρ | Verdict |
|---|---|---|---|---|---|
| stream | Spearman, stream outflow S against routed outflow R, across 10 zones, per run | −0.00647 | [−0.04441, +0.03239] | 300 of 300 | **NOT SUPPORTED** |

The interval includes zero. Routing outflow does not rank the zones as the stream does at this resolution. The registration makes no equivalence claim, so this is not evidence that routing ignores the stream. The primary is a single test at α = 0.05.

## Descriptive readings (not tested)

**Stream against base, paired by seed** (base is the canonical model with routing recorded and no stream):

| Outcome | Base | Stream | Difference, 95% interval |
|---|---|---|---|
| Novel viable per event | 0.00418 | 0.00948 | +0.00531, [+0.00512, +0.00549] |
| Viable per event | 0.52162 | 0.97217 | +0.45055, [+0.44551, +0.45555] |
| Novel viable per run | 54.2 | 122.9 | — |

The stream raises the share of viable output. Viable output per event goes from about half of events to almost all of them. The registration did not predict this, and the cause is not established here. The stream changes desire's walks through W_t, and that changes which tuples are visited. Viability itself is defined on W_d, which the stream never writes, so the change is in the visited tuples, not in the viability rule.

**Stream outflow and routed outflow by zone.**

| Zone | S (pooled) | R (pooled) | R/S |
|---|---|---|---|
| 0 | 59 887 | 1 026 323 | 17.1 |
| 1 | 59 972 | 1 789 247 | 29.8 |
| 2 | 60 286 | 877 092 | 14.5 |
| 3 | 59 627 | 1 776 562 | 29.8 |
| 4 | 59 750 | 775 632 | 13.0 |
| 5 | 60 059 | 953 267 | 15.9 |
| 6 | 59 926 | 1 161 034 | 19.4 |
| 7 | 59 741 | 1 209 333 | 20.2 |
| 8 | 59 451 | 878 505 | 14.8 |
| 9 | 59 745 | 1 224 091 | 20.5 |

The stream is almost uniform across zones (S from 59 451 to 60 286). Routed outflow is not. The variation in R/S, from 13.0 to 29.8, comes from the routing walk, not from the stream. That is why ρ is near zero: the ranking of R is set by the walk, and the stream's uniform input gives the ranking nothing to follow. A uniform stream leaves the test with little signal, as the registration anticipated.

**Exit counts.** Pooled exit shares by final zone: 0.073, 0.159, 0.068, 0.225, 0.039, 0.056, 0.112, 0.102, 0.069, 0.098 (zones 0–9). Zone 3 receives the largest share, zone 1 the next, and zone 4 the smallest.

**Readback at exits.** Per-run Spearman between stream outflow S and exit counts X: mean −0.00489, 95% interval [−0.04343, +0.03436], n = 300. The stream does not predict where outputs end.

**Stream_none against base.** Viable output per event falls to 0.15263 when routing is not recorded (base 0.52162). This comparison removes the routing record, not the stream, so it measures the record's role in viability and says nothing about the stream.

## What the registered result means for §7

- **Second disjunctive test, external stream read back at exits.** Not supported as registered. Routing outflow does not follow an external stream's distribution across zones in this model. The test is run; the §7 proposal is not supported in this form.
- **Mechanical coupling.** As the registration states, the stream writes W_p, which desire and routing both read. The result cannot separate readback from the stream's effect on the walks, and no decoupled null was registered. The NOT SUPPORTED verdict stands, and the reverse reading (that a stream would be read back if the coupling were removed) is not tested.
- **Descriptive effects.** The stream changes the visited tuples substantially (viable output per event rises from about 0.52 to 0.97). This is a measured consequence of adding an external input, reported as a descriptive result. It is not a readback result and needs its own registration before it is claimed.

## Post hoc (not registered)

Computed after the registered analyser ran, from the joined data:

- The per-arm means of events, viable per event, novel viable per event and novel viable per run (base, stream, stream_none) in the table above, except the stream-against-base differences, which the analyser prints.
- The event count and distinct-output checks in "Checks", which were made to test whether anything had gone wrong with the code or data.

These are descriptive. None changes the primary verdict, and none is a finding that needs a registration before it is stated.
