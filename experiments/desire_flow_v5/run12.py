"""Register 7 runner: single-swap ablation (flow11).
Cells C1 (orange, canonical), B02 (rewire:0.02), S1..S6 (single:k). Desire on, live learning.
Invalid-on-canonical single swaps are recorded as rows with invalid=True and are not run.
Usage: python3 run12.py START END OUT.jsonl"""
import json
import sys
from multiprocessing import Pool

import flow11 as flow

CELLS = [("C1", "orange"), ("B02", "rewire:0.02")] + [(f"S{k}", f"single:{k}") for k in range(1, 7)]


def job(args):
    seed, label, proc = args
    r = flow.run(seed, True, proc)
    r["cell"] = label
    return r


if __name__ == "__main__":
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs, invalid_rows = [], []
    for s in range(start, end):
        for lab, proc in CELLS:
            if proc.startswith("single:"):
                k = int(proc.split(":", 1)[1])
                if flow.single_swap_edges(s, k) is None:
                    invalid_rows.append({"seed": s, "cell": lab, "proc": proc, "invalid": True})
                    continue
            jobs.append((s, lab, proc))
    with Pool(4) as pool:
        rows = pool.map(job, jobs, chunksize=1)
    rows += invalid_rows
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote", len(rows), "rows,", len(invalid_rows), "invalid, to", out)
