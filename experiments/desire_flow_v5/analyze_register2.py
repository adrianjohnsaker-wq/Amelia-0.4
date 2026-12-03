"""Analyser for REGISTER_2_MECHANISM.md, implemented as registered.

Usage: python3 analyze_register2.py FILE.jsonl

Primary: rho(dQ, dnvp) over seeds, dQ = Q(C5)-Q(C1), dnvp = nvp(C5)-nvp(C1).
  Supported: 95% bootstrap CI excludes 0 and rho < 0. Reversed: CI excludes 0, rho > 0.
  Not resolved otherwise.
Secondary (CYC, L, C; Q is reported again in the Holm family): predicted rho < 0.
  Implementation of "Holm-adjusted CI excludes 0": two-sided bootstrap p-value per metric
  (2*min(P*(rho<=0), P*(rho>=0)), floor 1/10000), Holm step-down over the four metrics,
  supported if adjusted p < 0.05 and rho < 0.
Descriptive: per-cell means and pooled Spearman of viable/event with each metric (not tested).
"""
import json, random, sys
from collections import defaultdict
import numpy as np
import topo_metrics as TM

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(s for s in by if {"C1", "C5"} <= set(by[s]))
n = len(seeds)

def rank(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind="stable")
    r = np.empty(len(x)); r[order] = np.arange(len(x))
    for v in np.unique(x):
        idx = np.flatnonzero(x == v)
        if len(idx) > 1:
            r[idx] = r[idx].mean()
    return r

def spearman(a, b):
    ra, rb = rank(a), rank(b)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])

def boot(a, b):
    """Returns rho, percentile CI (95%), two-sided bootstrap p-value."""
    rng = random.Random(12345)
    a = np.asarray(a, float); b = np.asarray(b, float)
    rho = spearman(a, b)
    draws = []
    for _ in range(10000):
        idx = [rng.randrange(n) for _ in range(n)]
        draws.append(spearman(a[idx], b[idx]))
    d = np.sort(np.array([x for x in draws if not np.isnan(x)]))
    lo, hi = float(d[249]), float(d[9749])
    p_le = (np.sum(d <= 0) + 1) / (len(d) + 1)
    p_ge = (np.sum(d >= 0) + 1) / (len(d) + 1)
    p = min(1.0, 2 * min(p_le, p_ge))
    return rho, lo, hi, p

def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m; run = 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * ps[i])); adj[i] = run
    return adj

def nvp(cell, s):
    r = by[s][cell]; return r["novel_viable"] / r["events"]

def topo(cell, s):
    return TM.metrics_from_edges(TM.topology(cell, s))

M = {s: (topo("C1", s), topo("C5", s)) for s in seeds}
dn = [nvp("C5", s) - nvp("C1", s) for s in seeds]

metrics = ["Q", "CYC", "L", "C"]
res = {}
for key in metrics:
    dm = [M[s][1][key] - M[s][0][key] for s in seeds]
    res[key] = (dm,) + boot(dm, dn)
adj = holm([res[k][4] for k in metrics])

print(f"Seeds {seeds[0]}-{seeds[-1]} (n={n})")
print(f"Outcome dnvp = nvp(C5) - nvp(C1): mean {np.mean(dn):+.5f}, paired SD {np.std(dn, ddof=1):.5f}")
print("PRIMARY  (Q, CI rule, not Holm)")
dm, rho, lo, hi, p = res["Q"]
if lo > 0: v = "REVERSED (rho > 0)"
elif hi < 0: v = "SUPPORTED"
else: v = "NOT RESOLVED"
print(f"  rho(dQ, dnvp) = {rho:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  mean dQ {np.mean(dm):+.4f}  -> {v}")
print("SECONDARY (Holm across Q, CYC, L, C)")
for k, a in zip(metrics, adj):
    dm, rho, lo, hi, p = res[k]
    if a < 0.05 and rho < 0: v = "SUPPORTED"
    elif a < 0.05 and rho > 0: v = "REVERSED"
    else: v = "NOT SUPPORTED"
    print(f"  {k}: rho = {rho:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  p = {p:.4f}  Holm p = {a:.4f}  mean d{k} {np.mean(dm):+.4f}  -> {v}")
print("DESCRIPTIVE (not tested)")
cells = [c for c in ("C1", "C5", "C7", "CC") if all(c in by[s] for s in seeds)]
for c in cells:
    ms = [topo(c, s) for s in seeds] if c not in ("C1", "C5") else [M[s][0 if c == "C1" else 1] for s in seeds]
    means = {k: np.mean([x[k] for x in ms]) for k in ("Q", "L", "C", "CYC")}
    nv = np.mean([nvp(c, s) for s in seeds])
    vi = np.mean([by[s][c]["viable"] / by[s][c]["events"] for s in seeds])
    print(f"  {c}: Q {means['Q']:.3f}  L {means['L']:.3f}  C {means['C']:.3f}  CYC {means['CYC']:.1f}  nvp/event {nv:.5f}  viable/event {vi:.4f}")
pool_v = []; pool_m = {k: [] for k in ("Q", "L", "C", "CYC")}
for s in seeds:
    for idx, c in enumerate(("C1", "C5")):
        pool_v.append(by[s][c]["viable"] / by[s][c]["events"])
        for k in pool_m: pool_m[k].append(M[s][idx][k])
for k in pool_m:
    print(f"  Spearman viable/event vs {k} (pooled C1+C5, n={len(pool_v)}): {spearman(pool_v, pool_m[k]):+.3f}")
