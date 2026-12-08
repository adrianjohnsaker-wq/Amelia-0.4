"""Register 17 runner (v6, reachability control). Usage: python3 run17.py START END (END exclusive).
Seeds 14010-14309. Arms CANON (canonical gates), SHUF (degree-preserving shuffle, as Register 16),
SHUFR (degree-preserving shuffle that keeps exactly the canonical reachable pairs). Writes
chunk_R17_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow16

ARMS = {"CANON": {"proc": "flow", "gates": "canonical"},
        "SHUF": {"proc": "flow", "gates": "shuffled"},
        "SHUFR": {"proc": "flow", "gates": "reach_matched"}}


def job(args):
    seed, label = args
    r = flow16.run_cfg(seed, ARMS[label])
    r.update(seed=seed, register="R17", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R17_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
