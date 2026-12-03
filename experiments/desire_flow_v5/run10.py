"""Register 5 runner: fan-out controls. Cells RC (canonical out-degree, random targets),
RO (open out-degree, random targets), C1 canonical, C7 open, C5 shuffled (descriptive). Desire on.
Usage: python3 run10.py START END OUT.jsonl"""
import json
import sys
from multiprocessing import Pool

import flow10 as flow

CELLS = [("RC", "rand_canon"), ("RO", "rand_open"), ("C1", "orange"), ("C7", "open"), ("C5", "shuffled")]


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
