"""Pilot gate (C1 > C4 at point estimate) and confirmatory hypotheses H1-H5.
Usage: python3 analyze4.py runs.jsonl [pilot|confirm]"""
import json
import random
import sys
from collections import defaultdict

path = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "confirm"
rows = [json.loads(l) for l in open(path)]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
KEY = "novel_viable_per_1e5"
CELLS = ("C1", "C2", "C3", "C4", "C5", "C6", "D1")


def mean_of(cell, key=KEY):
    xs = [by[s][cell][key] for s in seeds if by[s][cell][key] is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def paired(a, b, key=KEY):
    vals = [by[s][a][key] - by[s][b][key] for s in seeds
            if by[s][a][key] is not None and by[s][b][key] is not None]
    n = len(vals)
    m = sum(vals) / n
    rng = random.Random(12345)
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    rng2 = random.Random(54321)
    hits = 0
    for _ in range(10000):
        s = sum(v if rng2.random() < 0.5 else -v for v in vals) / n
        hits += abs(s) >= abs(m) - 1e-15
    return {"n": n, "mean": m, "ci95": [boots[249], boots[9749]], "p": (hits + 1) / 10001}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    m = len(ps)
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def describe():
    for cell in CELLS:
        vpe = mean_of(cell, "viable_per_event") if cell not in ("C3", "C4") else float("nan")
        print(f"  {cell}: novel viable/1e5={mean_of(cell):8.1f}  distinct={mean_of(cell, 'distinct_outputs'):7.1f}  "
              f"gates used={mean_of(cell, 'gates_used_by_processing'):5.1f}  viable/event={vpe:.3f}")


if mode == "pilot":
    c1, c4 = mean_of("C1"), mean_of("C4")
    print(f"pilot seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)})")
    print(f"C1 (Full) mean novel viable per 1e5 = {c1:.1f}")
    print(f"C4 (both off) mean novel viable per 1e5 = {c4:.1f}")
    print("PILOT GATE C1 > C4 at point estimate:", c1 > c4)
    describe()
    same_events = all(
        by[s][c]["events"] == by[s]["C1"]["events"] for s in seeds for c in ("C2", "C5", "C6", "D1"))
    print("event counts identical across processing conditions (desire on):", same_events)
    print("fallbacks in processing runs:", sum(by[s][c]["fallbacks"] for s in seeds for c in ("C1", "C5", "C6", "D1")))
else:
    H = [
        ("H1 processing effect: C1 - C2", "C1", "C2", ">"),
        ("H2 topology specificity: C1 - C5", "C1", "C5", ">"),
        ("H3 beyond random processing: C1 - C6", "C1", "C6", ">"),
        ("H4 aim vs neither: C1 - C4", "C1", "C4", ">"),
        ("H5 flow alone vs neither: C2 - C4", "C2", "C4", ">"),
    ]
    res = [(name, paired(a, b), d) for name, a, b, d in H]
    adj = holm([r["p"] for _, r, _ in res])
    print(f"{'hypothesis':42s} {'mean':>10s} {'95% CI':>24s} {'p_holm':>8s}  verdict")
    for (name, r, d), pa in zip(res, adj):
        lo, hi = r["ci95"]
        if d == ">":
            v = "SUPPORTED" if (pa < 0.05 and lo > 0) else ("REVERSED" if (pa < 0.05 and r["mean"] < 0) else "not supported")
        else:
            v = "SUPPORTED" if (pa < 0.05 and (lo > 0 or hi < 0)) else "not supported"
        print(f"{name:42s} {r['mean']:10.1f} {f'[{lo:.1f}, {hi:.1f}]':>24s} {pa:8.4f}  {v}")
    print("\nDescriptive (not inference):")
    describe()
