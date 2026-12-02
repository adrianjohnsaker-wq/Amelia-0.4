"""Amended pilot gates G-A to G-D (AMENDMENT_1.md). Usage: python3 analyze_amended.py runs.jsonl"""
import json
import random
import sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
KEY = "novel_viable_per_1e5"


def paired(a, b, key=KEY):
    vals = [by[s][a][key] - by[s][b][key] for s in seeds]
    n = len(vals)
    m = sum(vals) / n
    rng = random.Random(12345)
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return m, boots[249], boots[9749]


def mean_of(cell, key):
    return sum(by[s][cell][key] for s in seeds if by[s][cell][key] is not None) / len(seeds)


m_ab, lo_ab, hi_ab = paired("C1", "C2")
m_ac, lo_ac, hi_ac = paired("C1", "C5")
viab_c1 = mean_of("C1", "viable_per_event")
viab_c2 = mean_of("C2", "viable_per_event")
min_distinct_c1 = min(by[s]["C1"]["distinct_outputs"] for s in seeds)
fallbacks = sum(by[s][c]["fallbacks"] for s in seeds for c in ("C1", "C2", "C5", "C6", "D1"))

gA = lo_ab > 0
gB = lo_ac > 0 or hi_ac < 0
gC = 0.05 < viab_c1 < 0.95 and 0.05 < viab_c2 < 0.95
gD = min_distinct_c1 >= 50

print(f"seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)})")
print(f"G-A processing: C1-C2 = {m_ab:.1f}  CI [{lo_ab:.1f}, {hi_ab:.1f}]  -> {'PASS' if gA else 'FAIL'}")
print(f"G-B topology:   C1-C5 = {m_ac:.1f}  CI [{lo_ac:.1f}, {hi_ac:.1f}]  -> {'PASS' if gB else 'FAIL'}")
print(f"G-C viability:  viable/event C1 = {viab_c1:.3f}, C2 = {viab_c2:.3f}  -> {'PASS' if gC else 'FAIL'}")
print(f"G-D output:     min distinct (C1) = {min_distinct_c1}  -> {'PASS' if gD else 'FAIL'}")
print(f"fallbacks in processing runs: {fallbacks}")
print("ALL AMENDED GATES PASS (confirmatory licensed):", gA and gB and gC and gD)
