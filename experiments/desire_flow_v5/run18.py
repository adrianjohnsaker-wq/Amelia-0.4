"""Register 18 runner (v6 density family). Usage: python3 run18.py START END (END exclusive). Seeds 14310-14609.
Arms D020, D040, D060, D080, D100: v6 routing on flow12.density_edges(seed, d). Writes chunk_R18_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow16

DENSITIES = [0.2, 0.4, 0.6, 0.8, 1.0]
ARMS = {f"D{int(round(d * 100)):03d}": {"proc": "flow", "gates": "density", "d": d} for d in DENSITIES}


def job(args):
    seed, label = args
    r = flow16.run_cfg(seed, ARMS[label])
    r.update(seed=seed, register="R18", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R18_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
