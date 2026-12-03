"""Analyser for REGISTER_5_FANOUT.md, as registered. Usage: python3 analyze_register5.py FILE.jsonl

Outcomes per seed: nvp = novel viable per event; via = viable per event.
Comparisons (paired by seed, mean difference, bootstrap over seeds, 10 000 resamples,
random.Random(12345), two-sided 98.75% percentile CI (Bonferroni over four comparisons)):
  A1 nvp(RO) - nvp(C7)    A2 via(RO) - via(C7)      (open reference)
  B1 nvp(RC) - nvp(C1)    B2 via(RC) - via(C1)      (canonical reference)
Equivalence margins (fixed, 10% of reference means from register 2):
  nvp: canonical 0.00039, open 0.00155     viable: canonical 0.0516, open 0.0520
Classification of a comparison:
  WITHIN   CI inside (-margin, +margin)            -> degree-explained for that outcome
  DIFFERS  CI excludes 0 and not within margin      -> not explained by out-degree
  UNRESOLVED otherwise
Claims:
  open outcome explained by out-degree   iff A1 and A2 WITHIN
  canonical outcome explained by out-degree iff B1 and B2 WITHIN
Descriptive: means of all five cells, loops, out-degree, realised comparisons vs C5 (shuffle).
"""
import json, random, sys
from collections import defaultdict
import numpy as np

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
CELLS = ["RC", "RO", "C1", "C7", "C5"]
seeds = sorted(s for s in by if all(c in by[s] for c in CELLS))
n = len(seeds)

def nvp(c, s):
    r = by[s][c]; return r["novel_viable"] / r["events"]
def via(c, s):
    r = by[s][c]; return r["viable"] / r["events"]

def boot(v):
    rng = random.Random(12345); v = np.asarray(v, float)
    means = sorted(float(np.mean([v[rng.randrange(n)] for _ in range(n)])) for _ in range(10000))
    return float(np.mean(v)), means[125], means[9874]

MARG = {"nvp_C1": 0.00039, "nvp_C7": 0.00155, "via_C1": 0.0516, "via_C7": 0.0520}
comps = {
    "A1 nvp(RO)-nvp(C7)": ([nvp("RO", s) - nvp("C7", s) for s in seeds], MARG["nvp_C7"]),
    "A2 via(RO)-via(C7)": ([via("RO", s) - via("C7", s) for s in seeds], MARG["via_C7"]),
    "B1 nvp(RC)-nvp(C1)": ([nvp("RC", s) - nvp("C1", s) for s in seeds], MARG["nvp_C1"]),
    "B2 via(RC)-via(C1)": ([via("RC", s) - via("C1", s) for s in seeds], MARG["via_C1"]),
}
print(f"Seeds {seeds[0]}-{seeds[-1]} (n={n})")
verdict = {}
for name, (d, m) in comps.items():
    mean, lo, hi = boot(d)
    if -m < lo and hi < m: v = "WITHIN margin"
    elif lo > 0 or hi < 0: v = "DIFFERS"
    else: v = "UNRESOLVED"
    verdict[name[:2]] = v
    print(f"  {name}: mean {mean:+.5f}  98.75% CI [{lo:+.5f}, {hi:+.5f}]  margin +/-{m}  -> {v}")
open_ok = verdict["A1"] == "WITHIN margin" and verdict["A2"] == "WITHIN margin"
canon_ok = verdict["B1"] == "WITHIN margin" and verdict["B2"] == "WITHIN margin"
print("CLAIM open outcome explained by out-degree:", "SUPPORTED" if open_ok else "NOT SUPPORTED")
print("CLAIM canonical outcome explained by out-degree:", "SUPPORTED" if canon_ok else "NOT SUPPORTED")
print("DESCRIPTIVE (means over seeds)")
for c in CELLS:
    print(f"  {c}: nvp/event {np.mean([nvp(c,s) for s in seeds]):.5f}  viable/event {np.mean([via(c,s) for s in seeds]):.4f}")
