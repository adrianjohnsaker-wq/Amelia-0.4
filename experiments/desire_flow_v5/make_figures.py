"""Figures for the manuscript (v0.6). Recomputes every plotted number from the per-seed data files.

Figure 1: viability contrasts (shuffle minus canonical, per register; random controls minus their references),
          paired by seed, percentile bootstrap 95% (10 000 resamples, random.Random(12345)). Descriptive
          convention for display; registered verdicts and intervals are in the result documents.
Figure 2: R6 rise fraction F(beta) on the registered grid (seeds 10210-11009), with the bootstrap interval
          for beta_50 shaded. F is computed from pooled nvp means as registered.

Usage: python3 make_figures.py   (writes figures/*.png)
"""
import json
import os
import random
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)


def load(name):
    rows = []
    for line in open(os.path.join(HERE, name)):
        r = json.loads(line)
        if r.get("events") and not r.get("invalid"):
            rows.append(r)
    return rows


def paired(rows, a, b, f, B=10000):
    by = {}
    for r in rows:
        by.setdefault(r["seed"], {})[r["cell"]] = r
    seeds = [s for s in by if a in by[s] and b in by[s]]
    d = [f(by[s][a]) - f(by[s][b]) for s in seeds]
    rng = random.Random(12345)
    n = len(d)
    means = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return st.mean(d), means[int(0.025 * B)], means[int(0.975 * B) - 1], n


viable = lambda r: r["viable"] / r["events"]
nvp = lambda r: r["novel_viable"] / r["events"]

# ---------- Figure 1: viability contrasts ----------
rows1 = [
    ("R1a shuffle − canonical", "register1_8570-8689.jsonl", "C5", "C1"),
    ("R2 shuffle − canonical", "register2_8690-8809.jsonl", "C5", "C1"),
    ("R3 shuffle − canonical", "register3_8810-9209.jsonl", "W100", "W00"),
    ("R4 shuffle − canonical", "register4_9210-9809.jsonl", "C5", "C1"),
    ("R5 shuffle − canonical", "register5_9810-10209.jsonl", "C5", "C1"),
    ("R6 shuffle − canonical", "register6_10210-11009.jsonl", "B100", "B00"),
    ("R5 RC − C1 (canonical out-degree)", "register5_9810-10209.jsonl", "RC", "C1"),
    ("R5 RO − C7 (open out-degree)", "register5_9810-10209.jsonl", "RO", "C7"),
]
res1 = []
for label, fn, a, b in rows1:
    m, lo, hi, n = paired(load(fn), a, b, viable)
    res1.append((label, m, lo, hi, n))
    print(f"{label:38s} n={n:4d} mean={m:+.4f} CI[{lo:+.4f},{hi:+.4f}]")

fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=200)
ys = list(range(len(res1)))[::-1]
for y, (label, m, lo, hi, n) in zip(ys, res1):
    colour = "#4a4a4a" if "shuffle" in label else "#7a3b2e"
    ax.plot([lo, hi], [y, y], color=colour, lw=2)
    ax.plot([m], [y], "o", color=colour, ms=5)
ax.axvline(0, color="#999999", lw=1, ls="--")
ax.set_yticks(ys)
ax.set_yticklabels([r[0] for r in res1], fontsize=8)
ax.set_xlabel("Viable amalgamations per event: paired difference, 95% bootstrap CI over seeds", fontsize=8)
ax.set_title("Figure 1. Viability contrasts by register (descriptive; each on its own seed set)", fontsize=9, loc="left")
ax.tick_params(axis="x", labelsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_viability_contrasts.png"))
plt.close(fig)

# ---------- Figure 2: R6 rise fraction ----------
r6 = load("register6_10210-11009.jsonl")
by = {}
for r in r6:
    by.setdefault(r["cell"], []).append(r)
grid = [("B00", 0.0), ("B02", 0.02), ("B05", 0.05), ("B10", 0.10), ("B15", 0.15), ("B20", 0.20), ("B25", 0.25)]
m = {c: st.mean(nvp(r) for r in by[c]) for c, _ in grid}
m["B100"] = st.mean(nvp(r) for r in by["B100"])
m0, m1 = m["B00"], m["B100"]
F = [(b, (m[c] - m0) / (m1 - m0)) for c, b in grid]
for b, f in F:
    print(f"beta={b:.2f}  F={f:.3f}")

# bootstrap for beta_50 (registered estimator: first grid crossing of 0.5, linear interpolation)
seeds = sorted({r["seed"] for r in r6})
nv = {(r["seed"], r["cell"]): nvp(r) for r in r6}
def beta50(sample):
    mm = {c: st.mean(nv[(s, c)] for s in sample) for c, _ in grid}
    mm["B100"] = st.mean(nv[(s, "B100")] for s in sample)
    ff = [0.0] + [(mm[c] - mm["B00"]) / (mm["B100"] - mm["B00"]) for c, _ in grid[1:]]
    bb = [0.0] + [b for _, b in grid[1:]]
    for i in range(1, len(bb)):
        if ff[i] >= 0.5:
            return bb[i - 1] + (0.5 - ff[i - 1]) * (bb[i] - bb[i - 1]) / (ff[i] - ff[i - 1])
    return float("nan")
point = beta50(seeds)
rng = random.Random(12345)
draws = []
for _ in range(10000):
    draws.append(beta50([seeds[rng.randrange(len(seeds))] for _ in seeds]))
draws = sorted(d for d in draws if d == d)
lo, hi = draws[249], draws[9749]
print(f"beta50 = {point:.4f}, 95% CI [{lo:.4f}, {hi:.4f}]")

fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
ax.axvspan(lo, hi, color="#d9c7b8", alpha=0.6, label="95% CI for β₅₀")
ax.axvline(point, color="#7a3b2e", lw=1.2, label=f"β₅₀ = {point:.3f}")
ax.axhline(0.5, color="#999999", lw=1, ls="--")
ax.axhline(1.0, color="#cccccc", lw=1, ls=":")
ax.plot([b for b, _ in F], [f for _, f in F], "o-", color="#4a4a4a", ms=5, lw=1.5, label="F(β), pooled means")
ax.set_xlabel("β (nominal attempt budget on the rewiring path)", fontsize=8)
ax.set_ylabel("rise fraction F(β)", fontsize=8)
ax.set_xlim(-0.005, 0.26)
ax.set_ylim(-0.05, 1.2)
ax.tick_params(labelsize=8)
ax.legend(fontsize=7, loc="lower right")
ax.set_title("Figure 2. R6 rise fraction on the registered grid (seeds 10210–11009, n = 800)", fontsize=9, loc="left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_r6_rise.png"))
plt.close(fig)
print("figures written to", OUT)
