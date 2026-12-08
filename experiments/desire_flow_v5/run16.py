"""Register 16 runner (v6 baseline). Usage: python3 run16.py START END  (END exclusive). Seeds 13710-14009.
Arms NONE (processing off), CANON (v6 routing on canonical gates), SHUF (v6 routing on the degree-preserving
shuffle of the canonical gates). Writes chunk_R16_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow16

ARMS = {"NONE": {"proc": "none"}, "CANON": {"proc": "flow", "gates": "canonical"}, "SHUF": {"proc": "flow", "gates": "shuffled"}}


def job(args):
    seed, label = args
    r = flow16.run_cfg(seed, ARMS[label])
    r.update(seed=seed, register="R16", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R16_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
