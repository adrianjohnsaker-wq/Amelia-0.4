#!/usr/bin/env python3
"""Stage 2b calibration runner (RULES_2b_cal.md). Seeds 7000-7019.
Logs graded proximity every 100 steps plus hit and accept timelines, for the single-shift
arm (true, shuffled), the no-shift control (true), and an R_HIT sweep (both cores)."""
import json, math, os, random, sys
from multiprocessing import Pool
import ndax1c as c
import ndax2b as b

SAMPLE = 100
D_NORM = math.sqrt(c.D)

def prox(w):
    tg = w.targets_now()
    best = 0.0
    for e in w.ws:
        f = w.efeat[e]
        dmin = min(math.sqrt(sum((x - y) ** 2 for x, y in zip(f, g))) for g in tg)
        best = max(best, 1.0 - dmin / D_NORM)
    return best

def run(job):
    seed, core, schedule, R = job
    c.R_HIT = R
    w = b.World2b(seed, c.build_core(core, seed), c.VIAB_AFF, c.VIAB_ACT, None)
    ar = random.Random(seed * 1000 + 11)
    cr = random.Random(seed * 1000 + 13)
    er = random.Random(seed * 1000 + 53)
    prox_series = []
    for t in range(b.HORIZON):
        if b.shift_now(schedule, t, 0, er):
            w.shift(t)
        if t % SAMPLE == 0:
            prox_series.append(prox(w))
        w.step(t, ar, cr, w.targets_now(), "active", 2.0, 1.0)
    return {"seed": seed, "core": core, "schedule": schedule, "R_HIT": R,
            "prox": prox_series, "hit_times": w.hit_times,
            "accept_times": w.accept_times, "syz_times": w.syz_times,
            "shift_times": w.shift_times, "survival": w.survival}

if __name__ == "__main__":
    out = sys.argv[1]
    seeds = range(7000, 7020)
    jobs = []
    for s in seeds:
        for core in ("true", "shuffled"):
            jobs.append((s, core, "single", 0.07))
        jobs.append((s, "true", "none", 0.07))
        for R in (0.12, 0.20, 0.30):
            for core in ("true", "shuffled"):
                jobs.append((s, core, "single", R))
    with Pool(4) as p:
        rows = p.map(run, jobs, chunksize=1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print("wrote", len(rows), "to", out)
