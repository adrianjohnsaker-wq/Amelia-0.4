# Result: Registration 15 (canonical-gate stream, outer exits)

**Status: pending model correction. Not in the manuscript.** The verdicts below are not evidence about readback (see the Validity check).

Registration: `REGISTER_15_CANONICAL_STREAM.md`, sealed at commit `50a20372`. Fresh seeds 13410–13709 (n = 300 per arm, 900 runs). Analyser: `analyze_register15.py`, run unchanged. Output: `analysis_register15.txt`. Joined data: `register15_13410-13709.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run15.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 150 rows.
- **No registered test was changed.** No seed was excluded; all 300 ρ values and all 300 Q values were defined.

## Registered verdicts (as the sealed rules give them)

| Primary | Statistic | Mean | 97.5% interval | Verdict |
|---|---|---|---|---|
| A | per-run Spearman ρ, stream against routed outflow, 10 zones | +0.09206 | [+0.07728, +0.10662] | SUPPORTED |
| B | Q(stream) − Q(stream_none), paired by seed | 0.00000 | [0.00000, 0.00000] | NOT SUPPORTED |

Q = (outer exit share) / (outer stream share), with OUTER = {0, 3, 6, 9}.

**These verdicts do not show readback.** The validity check below shows that the outputs in this model do not depend on the stream or on the routing record at all. Primary B is zero by construction. Primary A is positive because the stream and the routed outflow share the canonical gate structure, not because routing reads the stream. Neither verdict should be cited as evidence about readback.

## Validity check: the outputs do not depend on the stream

The sealed model builds each output tuple as `[raw[0]]` followed by the routing system's transitions (in `flow5.run`, in the block after `if system is None`). The desire walk's further choices `raw[1:]` are computed and then discarded. So the stream can influence the outputs only through the desire walk's random draws if those draws change the output, and they do not. The stream changes the endorsement matrix W_d through `choose(desire_rng, flat)`, which changes viability, and nothing else.

Checked on all 300 registered seeds:

| Comparison | Identical |
|---|---|
| Routed outflow, base against stream | 300 of 300 |
| Exit counts, base against stream | 300 of 300 |
| Output sequence digest, base against stream | 300 of 300 |
| Output sequence digest, stream against stream_none | 300 of 300 |

Also on consumed seed 8100 the four arms (base, uniform stream, canonical stream, canonical stream with no routing record) give the same output digest, while the desire walk's choices differ at 4 316 steps when the stream is on. The desire walk therefore changes, but its changes do not reach the outputs.

Consequences:
- The stream and the routing record affect viability and the nvp measure, which filters outputs by viability. They do not change which tuples are produced, where they end, or how much routed outflow each zone carries.
- Primary B is zero because `stream` and `stream_none` produce identical exit counts. The ratio Q is the same in both arms by construction.
- Primary A measures a correlation between two quantities that do not interact. The stream's placement follows the canonical gate weights, and so does the routing outflow. That shared structure plausibly accounts for the positive ρ. This is not tested here. A permuted-stream control would test it and is not registered.
- **Register 14 has the same structure.** Its near-zero ρ is consistent with the same invariance, and its readback test could not have detected a readback either. §5.16 of the manuscript describes the confound as one between readback and the walk. The stronger statement is that the stream does not reach the outputs, so the readback test cannot return a positive result in this model.

## Checks

- **stream_none.** Routed outflow is zero and ρ is undefined in all 300 runs.
- **Arrivals.** Mean 2 005.3 per run, against an expected 2 000.
- **Events.** Identical across base and stream in all 300 runs.

## Descriptive readings (not tested)

- **Q against 1.** Q(stream) and Q(stream_none) are both 1.68 (97.5% interval [1.672, 1.687]). The outer exit share is about 1.7 times the outer stream share in both arms. That ratio comes from the routing walk's structure and does not depend on the stream.
- **Stream against base.** Novel viable per event +0.00009 [−0.00005, +0.00022]; viable per event −0.00332 [−0.01038, +0.00384]. Both include zero. Placing the stream on the canonical gates changes viability much less than the uniform stream did in Register 14 (where viable output per event rose from 0.52 to 0.97). The placement of the stream therefore governs how far it reaches the endorsement matrix.
- **By zone.** Pooled stream outflow ranges from 20 954 (zone 6) to 85 421 (zone 7). Routed outflow per unit of stream ranges from 12.1 (zone 2) to 55.3 (zone 6). Exit shares are 0.039 to 0.225, with the largest at zone 3 and the next at zone 1.

## Post hoc (not registered)

- The equality checks in "Validity check" were made after the analyser ran, to explain the identical Q values. The mechanism is read from `flow5.run`, not from a registered outcome.
- The per-zone table above was computed after the analyser ran.

## What this register does and does not show

- It does not show readback. Its primary verdicts are artefacts of the model's structure: an invariance of the outputs to the stream and the record, and a shared canonical structure between the stream and routing.
- It shows that the model's processing record affects viability only. That is a finding about the model, and it bears on how §3.3 and §5 describe the record's role.
- Any test of readback in this model needs a change to the model, so that the record or the stream reaches the outputs. That change needs its own design and seal, and the sealed registers would then need a robustness check.
