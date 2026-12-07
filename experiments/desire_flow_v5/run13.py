"""Programme 8-13 runner. Usage: python3 run13.py R8|R9|R10|R11|R12|R13
Writes register<N>_<start>-<end>.jsonl, one row per seed and arm, in seed order.
Arms and seed ranges are fixed in REGISTER_8_13_PROGRAMME.md."""
import json
import sys
from multiprocessing import Pool

import flow12

REG = {
    "R8": (11410, 11610, ["D+", "D0", "Dm", "L"]),
    "R9": (11610, 11910, ["d020", "d040", "d060", "d080", "d100"]),
    "R10": (11910, 12210, ["none", "single", "incl"]),
    "R11": (12210, 12510, ["canon", "cap", "uncap"]),
    "R12": (12510, 12810, ["res_off", "res_on"]),
    "R13": (12810, 13110, ["C1", "C5", "RI"]),
}


def job(args):
    reg, seed, label = args
    r = flow12.run_cfg(seed, flow12.cfg_for(label, seed))
    r.update(seed=seed, register=reg, cell=label)
    return r


if __name__ == "__main__":
    reg = sys.argv[1]
    start, end, cells = REG[reg]
    out = f"register{reg[1:]}_{start}-{end - 1}.jsonl"
    jobs = [(reg, s, c) for s in range(start, end) for c in cells]
    with Pool(4) as pool, open(out, "w") as f:
        for r in pool.imap(job, jobs, chunksize=1):
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
    print("wrote", len(jobs), "rows to", out)
