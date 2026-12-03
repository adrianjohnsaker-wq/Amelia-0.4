"""Analyser for REGISTER_3_REWIRING.md, as registered. Usage: python3 analyze_register3.py FILE.jsonl

Per seed: nvp(beta) for beta in {0, .25, .5, .75, 1}; slope = OLS slope of nvp on beta.
Primary: mean slope over seeds. Secondary A: nvp(W100) - nvp(W00) (endpoint replication).
Both: bootstrap over seeds (10 000 resamples, random.Random(12345)), two-sided 97.5% percentile CI
(Bonferroni over the two tests). Supported = CI excludes 0 with the predicted sign (> 0).
Descriptive: curve means, viability, realised rewiring (accepted swaps, fraction of canonical
non-loop edges changed), topology metrics along the path. Not tested.
"""
import json, random, sys
from collections import defaultdict
import numpy as np
import flow9 as F
import topo_metrics as TM

BETAS = [0.0, 0.25, 0.5, 0.75, 1.0]
LABELS = ["W00", "W25", "W50", "W75", "W100"]

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(s for s in by if all(l in by[s] for l in LABELS))
n = len(seeds)
X = np.array(BETAS)
Xc = X - X.mean()

def nvp(lab, s):
    r = by[s][lab]; return r["novel_viable"] / r["events"]

Y = np.array([[nvp(l, s) for l in LABELS] for s in seeds])   # n x 5
slopes = Y @ Xc / np.sum(Xc ** 2)
endpoint = Y[:, 4] - Y[:, 0]

def boot_mean(v):
    rng = random.Random(12345); v = np.asarray(v, float)
    means = sorted(float(np.mean([v[rng.randrange(n)] for _ in range(n)])) for _ in range(10000))
    return float(np.mean(v)), means[250], means[9749]

def decide(mean, lo, hi):
    if lo > 0: return "SUPPORTED (slope > 0)"
    if hi < 0: return "REVERSED (slope < 0)"
    return "NOT RESOLVED"

print(f"Seeds {seeds[0]}-{seeds[-1]} (n={n})")
m, lo, hi = boot_mean(slopes)
print(f"PRIMARY: mean slope of nvp on beta = {m:+.6f} per unit beta, 97.5% CI [{lo:+.6f}, {hi:+.6f}]  -> {decide(m, lo, hi)}")
m2, lo2, hi2 = boot_mean(endpoint)
v2 = "SUPPORTED (endpoint > 0)" if lo2 > 0 else ("REVERSED" if hi2 < 0 else "NOT RESOLVED")
print(f"SECONDARY A: mean nvp(W100) - nvp(W00) = {m2:+.6f}, 97.5% CI [{lo2:+.6f}, {hi2:+.6f}]  -> {v2}")
print("DESCRIPTIVE along the path (means over seeds)")
canon = {(i, j) for i, j, _ in F._orange_edges() if i != j}
nonloop = len(canon)
for b, lab in zip(BETAS, LABELS):
    nv = np.mean([nvp(lab, s) for s in seeds])
    vi = np.mean([by[s][lab]["viable"] / by[s][lab]["events"] for s in seeds])
    changed, accs, mets = [], [], defaultdict(list)
    for s in seeds:
        e, a = F.rewired_edges(s, b)
        now = {(i, j) for i, j, _ in e if i != j}
        changed.append(len(canon - now) / nonloop); accs.append(a)
        mt = TM.metrics_from_edges(e)
        for k in ("Q", "L", "C", "CYC"): mets[k].append(mt[k])
    print(f"  beta {b:<4}  nvp/event {nv:.5f}  viable/event {vi:.4f}  accepted swaps {np.mean(accs):6.1f}  "
          f"edges changed {np.mean(changed):.3f}  Q {np.mean(mets['Q']):.3f}  L {np.mean(mets['L']):.3f}  "
          f"C {np.mean(mets['C']):.3f}  CYC {np.mean(mets['CYC']):.1f}")
