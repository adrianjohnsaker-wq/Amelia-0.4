#!/usr/bin/env python3
"""Stage 2a runner: {uncapped, depth-2} x {true, shuffled}, moderate viability, active a=2."""
import json, os, sys
from multiprocessing import Pool
import ndax1c as c

CELLS = [("active", 2.0, 1.0, core, "moderate", cap)
         for core in ("true", "shuffled") for cap in (None, 2)]

if __name__ == "__main__":
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(s, cell) for s in range(start, end) for cell in CELLS]
    with Pool(4) as pool:
        rows = pool.map(c.run_one, jobs, chunksize=1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote %d rows to %s" % (len(rows), out))
