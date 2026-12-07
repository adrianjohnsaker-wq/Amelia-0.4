"""Chunked driver for Programme 8-13. Calls the sealed job() of run13.py unchanged, over a
seed sub-range, so that a long register can run in foreground pieces. Output rows are
identical to run13.py; the chunk files are joined in seed order to the full register file.
Usage: python3 run13_chunk.py R8 START END   (END exclusive)"""
import json
import sys
from multiprocessing import Pool

import run13

if __name__ == "__main__":
    reg, s0, s1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    _, _, cells = run13.REG[reg]
    jobs = [(reg, s, c) for s in range(s0, s1) for c in cells]
    out = f"chunk_{reg}_{s0}-{s1 - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(run13.job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
