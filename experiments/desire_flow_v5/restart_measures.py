"""Reads the sealed v5 confirmatory records and computes the three measures in the restart statement:
1. flow intensity (events per 1e5 steps), 2. novelty per unit flow (novel viable per event),
3. processing effect (novelty per flow, Full vs flow alone vs flow+shuffled). Descriptive; no new runs.
Usage: python3 restart_measures.py confirmatory_8200-8249.jsonl"""
import json, sys, random
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
def per_event(cell, s):
    r = by[s][cell]
    return r["novel_viable_per_1e5"] / r["events_per_1k"] / 100 if r["events_per_1k"] else 0.0
def boot(vals, rng):
    n = len(vals)
    b = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return b[249], b[9749]
rng = random.Random(7)
print(f"seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)})")
print("1. flow intensity, events per 1e5 steps:", round(sum(by[s]["C1"]["events_per_1k"] for s in seeds)/len(seeds)*100, 1),
      "(identical across C1, C2, C5, C6 by construction: same desire process)")
print("2. novelty per unit flow (novel viable per event):")
for cell in ("C1", "C2", "C5", "C6", "D1"):
    v = [per_event(cell, s) for s in seeds]
    print(f"   {cell}: {sum(v)/len(v):.5f}")
print("3. processing effect (paired by seed, novel viable per event, mean and 95% CI):")
for a, b in (("C1", "C2"), ("C1", "C5"), ("C1", "C6"), ("C5", "C6")):
    d = [per_event(a, s) - per_event(b, s) for s in seeds]
    lo, hi = boot(d, rng)
    print(f"   {a} - {b}: {sum(d)/len(d):+.5f}  [{lo:+.5f}, {hi:+.5f}]")
