#!/usr/bin/env python3
"""Exact-reproduction drift anchor (AMENDMENT_2a_anchor.md).
Re-runs the current code on the shared seed subset 3000-3004, both cores, moderate
viability, active a=2, uncapped, and compares every field of each run with the sealed
Stage 1c row, excluding only the 'cell' label (which gained a '|moderate' suffix in 1c).
Exit status 0 = bit-exact reproduction on all compared fields."""
import json, sys
import ndax1c as c

SEEDS = range(3000, 3005)
CORES = ("true", "shuffled")
sealed = {}
for line in open("results/stage1c/runs.jsonl"):
    r = json.loads(line)
    if r["seed"] in SEEDS and r["viab_level"] == "moderate" and r["core"] in CORES:
        sealed[(r["seed"], r["core"])] = r

mismatches, compared = [], 0
for seed in SEEDS:
    for core in CORES:
        new = c.run_one((seed, ("active", 2.0, 1.0, core, "moderate", None)))
        old = sealed[(seed, core)]
        for k in old:
            if k == "cell" or k not in new:
                continue
            compared += 1
            if old[k] != new[k]:
                mismatches.append((seed, core, k, old[k], new[k]))

print("seeds", list(SEEDS), "cores", list(CORES))
print("fields compared", compared, "mismatches", len(mismatches))
for m in mismatches[:10]:
    print("MISMATCH", m)
sys.exit(0 if not mismatches and compared == 360 else 1)
