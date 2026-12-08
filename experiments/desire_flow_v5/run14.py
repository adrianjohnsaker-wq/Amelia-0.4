"""Register 14 runner. Usage: python3 run14.py START END  (END exclusive). Seeds 13110-13409.
Arms base, stream, stream_none (flow14.cfg_for). Writes chunk_R14_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow14

ARMS = ["base", "stream", "stream_none"]


def job(args):
    seed, label = args
    r = flow14.run_cfg(seed, flow14.cfg_for(label, seed))
    r.update(seed=seed, register="R14", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R14_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
