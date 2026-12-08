"""Register 15 runner. Usage: python3 run15.py START END  (END exclusive). Seeds 13410-13709.
Arms base, stream, stream_none (flow15.cfg_for). Writes chunk_R15_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow15

ARMS = ["base", "stream", "stream_none"]


def job(args):
    seed, label = args
    r = flow15.run_cfg(seed, flow15.cfg_for(label, seed))
    r.update(seed=seed, register="R15", cell=label)
    return r


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    jobs = [(s, c) for s in range(start, end) for c in ARMS]
    out = f"chunk_R15_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
