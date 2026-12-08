"""Register 22 runner (uniform null, v6). Usage: python3 run22.py START END  (END exclusive). Seeds 15510-15809.
Arms CANON (routed) and UNI (length-matched uniform unrouted walk, built in the same run). Writes chunk_R22_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow22
from analysis_nulls import arm_row

REG = "R22"
CELLS = ("CANON", "UNI")


def job(seed):
    r = flow22.run_cfg(seed, {"proc": "flow", "gates": "canonical", "control": True})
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
