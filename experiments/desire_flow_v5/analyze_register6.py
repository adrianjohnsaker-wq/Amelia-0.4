"""Analyser for REGISTER_6_BREAKPOINT.md, as registered. Usage: python3 analyze_register6.py FILE.jsonl

Per seed, nvp at beta in GRID; plateau reference P = nvp at beta = 1 (cell B100).
Pooled over seeds: m_b = mean nvp at beta b; rise fraction F(b) = (m_b - m_0) / (m_1 - m_0).
Half-rise point beta50 = first crossing of F >= 0.5 on the grid, linearly interpolated between grid
points (F(0) = 0). beta90 likewise at 0.9. Bootstrap over seeds: 10 000 resamples, random.Random(12345),
two-sided 95% percentile CI. Undefined draws (no crossing on the grid) are counted and reported.
Decision on beta50: SHARP if CI upper <= 0.05; GRADUAL if CI lower >= 0.075; else UNRESOLVED.
Secondary (reported with CI, no decision): F(0.02), beta90.
Descriptive: accepted swaps and realised edge change at each grid point (mean over seeds).
"""
import json, random, sys
from collections import defaultdict
import numpy as np
import flow9 as F9

GRID = [0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25]
LAB = ["B00", "B02", "B05", "B10", "B15", "B20", "B25"]
PLAT = "B100"

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(s for s in by if all(c in by[s] for c in LAB + [PLAT]))
n = len(seeds)
Y = np.array([[by[s][c]["novel_viable"] / by[s][c]["events"] for c in LAB] for s in seeds])
P = np.array([by[s][PLAT]["novel_viable"] / by[s][PLAT]["events"] for s in seeds])


def rise_curve(idx):
    m = Y[idx].mean(axis=0)
    p = P[idx].mean()
    return (m - m[0]) / (p - m[0])


def cross(Fc, level):
    for k in range(1, len(GRID)):
        if Fc[k] >= level:
            x0, x1, f0, f1 = GRID[k - 1], GRID[k], Fc[k - 1], Fc[k]
            return x0 + (level - f0) * (x1 - x0) / (f1 - f0)
    return None


def ci(vals):
    v = np.array([x for x in vals if x is not None], float)
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)), len(v)


rng = random.Random(12345)
draws50, draws90, draws02 = [], [], []
idx_all = np.arange(n)
for _ in range(10000):
    idx = np.array([rng.randrange(n) for _ in range(n)])
    Fb = rise_curve(idx)
    draws50.append(cross(Fb, 0.5)); draws90.append(cross(Fb, 0.9)); draws02.append(float(Fb[1]))

F0 = rise_curve(idx_all)
b50 = cross(F0, 0.5); b90 = cross(F0, 0.9)
lo50, hi50, k50 = ci(draws50)
lo90, hi90, k90 = ci(draws90)
lo02, hi02 = (float(np.percentile(draws02, 2.5)), float(np.percentile(draws02, 97.5)))

print(f"Seeds {seeds[0]}-{seeds[-1]} (n={n})")
print(f"Pooled mean nvp: " + ", ".join(f"b={b:g}: {m:.5f}" for b, m in zip(GRID, Y.mean(axis=0))) + f", plateau b=1: {P.mean():.5f}")
print("Rise fraction F(b): " + ", ".join(f"{b:g}: {f:.3f}" for b, f in zip(GRID, F0)))
print(f"PRIMARY beta50 (half-rise): {b50 if b50 is None else round(b50, 4)}  95% bootstrap CI [{lo50:.4f}, {hi50:.4f}]  (defined in {k50}/10000 draws)")
if b50 is None:
    verdict = "UNRESOLVED (no half-rise on grid)"
elif hi50 <= 0.05:
    verdict = "SHARP (half the rise completed by 0.05)"
elif lo50 >= 0.075:
    verdict = "GRADUAL (half-rise located at or beyond 0.075)"
else:
    verdict = "UNRESOLVED"
print(f"DECISION: {verdict}")
print(f"SECONDARY F(0.02) = {F0[1]:.3f}  95% CI [{lo02:.3f}, {hi02:.3f}]")
print(f"SECONDARY beta90: {b90 if b90 is None else round(b90, 4)}  95% CI [{lo90:.4f}, {hi90:.4f}]  (defined in {k90}/10000 draws)")
print("DESCRIPTIVE viable per event along the grid (mean over seeds)")
Vv = np.array([[by[s][c]["viable"] / by[s][c]["events"] for c in LAB + [PLAT]] for s in seeds])
print("  " + ", ".join(f"b={b:g}: {v:.4f}" for b, v in zip(GRID + [1.0], Vv.mean(axis=0))))
print("DESCRIPTIVE realised rewiring along the grid (mean over seeds)")
canon = {(i, j) for i, j, _ in F9._orange_edges() if i != j}
for b in GRID:
    acc, chg = [], []
    for s in seeds:
        e, a = F9.rewired_edges(s, b)
        now = {(i, j) for i, j, _ in e if i != j}
        acc.append(a); chg.append(len(canon - now) / len(canon))
    print(f"  beta {b:<5} accepted swaps {np.mean(acc):6.1f}   canonical non-loop edges changed {np.mean(chg):.3f}")
