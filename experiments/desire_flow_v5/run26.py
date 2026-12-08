"""Register 26 runner (stream channels, v6). Usage: python3 run26.py START END  (END exclusive). Seeds 16710-17009.
Six arms per seed: NONE_OFF, NONE_STREAM, ROUTE_OFF, ROUTE_STREAM, WALK_OFF, TIE_OFF (see REGISTER_26).
Writes chunk_R26_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow23

ARMS = {
    "NONE_OFF": {"proc": "none", "gates": "canonical", "stream": False},
    "NONE_STREAM": {"proc": "none", "gates": "canonical", "stream": True},
    "ROUTE_OFF": {"proc": "flow", "gates": "canonical", "stream": False},
    "ROUTE_STREAM": {"proc": "flow", "gates": "canonical", "stream": True},
    "WALK_OFF": {"proc": "flow", "gates": "canonical", "stream": True, "walk_reads_wp": False},
    "TIE_OFF": {"proc": "flow", "gates": "canonical", "stream": True, "route_reads_wp": False},
}


def row(r, seed, cell):
    e = r["events"]
    return {
        "seed": seed, "register": "R26", "cell": cell, "events": e,
        "viable": r["viable"], "novel_viable": r["novel_viable"],
        "viable_per_event": r["viable"] / e if e else None,
        "novel_viable_per_event": r["novel_viable"] / e if e else None,
        "distinct_outputs": r["distinct_outputs"], "mean_flow_length": r["mean_flow_length"],
        "jumps": r["jumps"], "rho": r.get("rho"), "digest": r["seq_digest"],
    }


def job(seed):
    return [row(flow23.run_cfg(seed, cfg), seed, label) for label, cfg in ARMS.items()]


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    out = f"chunk_R26_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for rows in pool.imap(job, range(start, end), chunksize=1):
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", 6 * (end - start), "rows to", out)
