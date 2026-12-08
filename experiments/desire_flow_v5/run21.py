"""Register 21 runner (length-matched unrouted control, v6). Usage: python3 run21.py START END  (END exclusive).
Seeds 15210-15509. Each run of flow21 (canonical gates, control on) gives two rows per seed:
CANON (the routed output) and LEN (the length-matched unrouted walk built inside the same run).
Writes chunk_R21_<start>-<end-1>.jsonl."""
import json
import sys
from multiprocessing import Pool

import flow21


def job(seed):
    r = flow21.run_cfg(seed, {"proc": "flow", "gates": "canonical", "control": True})
    e = r["events"]
    canon = dict(r)
    canon.update(cell="CANON")
    ln = {
        "seed": seed,
        "events": e,
        "viable": r["ctl_viable"],
        "novel": r["ctl_novel"],
        "novel_viable": r["ctl_novel_viable"],
        "viable_per_event": (r["ctl_viable"] / e) if e else None,
        "novel_viable_per_event": (r["ctl_novel_viable"] / e) if e else None,
        "distinct_outputs": r["ctl_distinct_outputs"],
        "mean_flow_length": r["ctl_mean_length"],
        "gate_steps": 0,
        "jumps": 0,
        "cell": "LEN",
    }
    canon.update(register="R21", seed=seed)
    ln.update(register="R21")
    return [canon, ln]


if __name__ == "__main__":
    start, end = int(sys.argv[1]), int(sys.argv[2])
    seeds = list(range(start, end))
    out = f"chunk_R21_{start}-{end - 1}.jsonl"
    with Pool(4) as pool, open(out, "w") as f:
        for rows in pool.imap(job, seeds, chunksize=1):
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", 2 * len(seeds), "rows to", out)
