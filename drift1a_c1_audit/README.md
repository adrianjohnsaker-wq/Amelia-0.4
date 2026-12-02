# C1 segmented live audit

`segment_replay.py` replays the whole DRIFT-1A-C1 live record on `amelia-1.0`
exactly, split into segments that can run in parallel. It is used by the
`Amelia C1 segmented live audit` workflow (dispatch only). The single-job
`Amelia C1 independent live audit` is unchanged.

Why: a full replay costs about 0.35–0.39 s per tick, flat across the record,
mostly in BLS signature verification. Past roughly 60,000 ticks a single replay
no longer fits a hosted runner's six-hour job limit.

How it works:

1. **plan** opens the record with the genesis-frozen `Engine`, which checks the
   genesis seal, frozen-file digests, the chunk hash chain, and tick and round
   order. It then splits the chunks into at most eight contiguous segments of
   roughly equal tick count, and records every chunk's SHA-256.
2. **segment** replays each chunk from the previous chunk's committed arm
   states (fresh genesis graphs for chunk 0). It first requires that restoring
   those states reproduces them exactly. Every tick record and the chunk's final
   states must then match.
3. **combine** requires every planned chunk to be covered once, with the
   planned digests, and every chunk to pass. It then verifies the genesis RFC
   3161 token with OpenSSL and commits a new evidence file,
   `drift1a_c1/evidence/LIVE-segmented-audit-<run>.json`, to `amelia-1.0`.

Every live `run` invocation also resumed from the last chunk's committed states,
so a segment starts exactly where the recorder itself restarted. With the restore
check, all segments matching implies the single replay from genesis matches.

Only the combine job joins the recorder's `amelia-c1-continuous` concurrency
group. The record commit is pinned in the plan job, so ticks admitted while the
audit runs are not covered by it.

Local use, from the root of an `amelia-1.0` checkout with
`drift1a_c1/requirements.txt` installed:

```bash
python path/to/segment_replay.py plan --shards 8 --out plan.json
python path/to/segment_replay.py segment --plan plan.json --shard 0 --out segment-0.json
python path/to/segment_replay.py combine --plan plan.json segment-*.json
```
