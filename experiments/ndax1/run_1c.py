#!/usr/bin/env python3
"""Stage 1c confirmatory runner: {true, shuffled} x 5 viability arms, active a=2, seeds 3000-3049."""
import json, os, sys
from multiprocessing import Pool
import ndax1c as c

LEVELS = list(c.VIABILITY)
CELLS = [("active", 2.0, 1.0, core, lvl) for core in ("true", "shuffled") for lvl in LEVELS]

if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    out = sys.argv[3]
    jobs = [(s, cell) for s in range(start, end) for cell in CELLS]
    with Pool(4) as pool:
        rows = pool.map(c.run_one, jobs, chunksize=1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote %d rows to %s" % (len(rows), out))
