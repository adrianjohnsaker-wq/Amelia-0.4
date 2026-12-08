"""Register 24 runner (feedback variant, zeta = 0.05, v6 + v7 intensity term). Usage: python3 run24.py START END.
Seeds 16110-16409. Arms CANON, WALK, UNI, all built in the same feedback run. Writes chunk_R24_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow22
from analysis_nulls import arm_row

REG = "R24"
CELLS = ("CANON", "WALK", "UNI")


def job(seed):
    r = flow22.run_cfg(seed, {"proc": "flow", "gates": "canonical", "zeta": 0.05, "control": True})
    return [arm_row(r, seed, REG, c) for c in CELLS]


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    out = f"chunk_{REG}_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for rows in pool.imap(job, range(start, end), chunksize=1):
            for row in rows:
                f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
    print("wrote", (end - start) * len(CELLS), "rows to", out)
