"""Register 19 runner (v7 feedback). Usage: python3 run19.py START END  (END exclusive). Seeds 14610-14909.
Arms ZERO (canonical, zeta 0), FB (canonical, zeta 0.05), ZSHUF (shuffled, zeta 0), FSHUF (shuffled, zeta 0.05).
Writes chunk_R19_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow19

ARMS = {
    "ZERO": {"proc": "flow", "gates": "canonical", "zeta": 0.0},
    "FB": {"proc": "flow", "gates": "canonical", "zeta": 0.05},
    "ZSHUF": {"proc": "flow", "gates": "shuffled", "zeta": 0.0},
    "FSHUF": {"proc": "flow", "gates": "shuffled", "zeta": 0.05},
}


def job(args):
    seed, label = args
    r = flow19.run_cfg(seed, ARMS[label])
    r.update(seed=seed, register="R19", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R19_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
