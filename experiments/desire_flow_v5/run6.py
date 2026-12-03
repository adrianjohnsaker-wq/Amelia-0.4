"""Run conditions C1-C6 and diagnostic D1 over a seed range, in parallel.
Usage: python3 run6.py START END OUT.jsonl"""
import json
import sys
from multiprocessing import Pool

import flow6 as flow5

CELLS = [
    ("C1", True, "orange"), ("C2", True, "none"), ("C3", False, "orange"),
    ("C4", False, "none"), ("C5", True, "shuffled"), ("C6", True, "random"),
    ("D1", True, "orange_frozen"),
    ("C7", True, "open"),
]


def job(args):
    seed, label, desire_on, proc = args
    r = flow5.run(seed, desire_on, proc)
    r["cell"] = label
    return r


if __name__ == "__main__":
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(s, lab, d, p) for s in range(start, end) for (lab, d, p) in CELLS]
    with Pool(4) as pool:
        rows = pool.map(job, jobs, chunksize=1)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote", len(rows), "rows to", out)
