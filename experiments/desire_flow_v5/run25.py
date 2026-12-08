"""Register 25 runner (readback variant: stream into the record, v6). Usage: python3 run25.py START END.
Seeds 16410-16709. Two routed runs per seed: NOSTREAM and STREAM (uniform cells, p = 0.1, KAPPA_EXT = 1.0).
Writes chunk_R25_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow22
from analysis_nulls import arm_row

REG = "R25"


def job(seed):
    base = {"proc": "flow", "gates": "canonical"}
    r0 = flow22.run_cfg(seed, dict(base, stream=False))
    r1 = flow22.run_cfg(seed, dict(base, stream=True))
    return [arm_row(r0, seed, REG, "NOSTREAM"), arm_row(r1, seed, REG, "STREAM")]


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    out = f"chunk_{REG}_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for rows in pool.imap(job, range(start, end), chunksize=1):
            for row in rows:
                f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
    print("wrote", 2 * (end - start), "rows to", out)
