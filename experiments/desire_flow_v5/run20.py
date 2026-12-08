"""Register 20 runner (path-matched comparison, v6). Usage: python3 run20.py START END  (END exclusive).
Seeds 14910-15209. Arms CANON (canonical gates) and SHUFP (path-matched shuffle, flow20.path_matched_edges).
Writes chunk_R20_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow20

ARMS = {
    "CANON": {"proc": "flow", "gates": "canonical"},
    "SHUFP": {"proc": "flow", "gates": "path_matched"},
}


def job(args):
    seed, label = args
    r = flow20.run_cfg(seed, ARMS[label])
    r.update(seed=seed, register="R20", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R20_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
