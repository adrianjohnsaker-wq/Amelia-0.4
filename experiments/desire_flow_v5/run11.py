"""Register 6 runner: break-point grid on the rewiring path (flow9 rewire:beta).
Cells B00, B02, B05, B10, B15, B20, B25 (beta 0 .. 0.25) and B100 (beta = 1, plateau reference). Desire on.
Usage: python3 run11.py START END OUT.jsonl"""
import json
import sys
from multiprocessing import Pool

import flow9 as flow

CELLS = [("B00", "rewire:0.0"), ("B02", "rewire:0.02"), ("B05", "rewire:0.05"), ("B10", "rewire:0.1"),
         ("B15", "rewire:0.15"), ("B20", "rewire:0.2"), ("B25", "rewire:0.25"), ("B100", "rewire:1.0")]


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
