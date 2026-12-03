"""Register 3 runner: rewiring path cells W00..W100 (beta = 0, .25, .5, .75, 1), desire on.
Usage: python3 run9.py START END OUT.jsonl"""
import json
import sys
from multiprocessing import Pool

import flow9 as flow

CELLS = [("W00", "rewire:0.0"), ("W25", "rewire:0.25"), ("W50", "rewire:0.5"),
         ("W75", "rewire:0.75"), ("W100", "rewire:1.0")]


def job(args):
    seed, label, proc = args
    r = flow.run(seed, True, proc)
    r["cell"] = label
    return r


if __name__ == "__main__":
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(s, lab, p) for s in range(start, end) for (lab, p) in CELLS]
    with Pool(4) as pool:
        rows = pool.map(job, jobs, chunksize=1)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote", len(rows), "rows to", out)
