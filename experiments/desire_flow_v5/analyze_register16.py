"""Sealed analyser for Register 16 (REGISTER_16_V6_BASELINE.md). Fixed before any run.
Usage: python3 analyze_register16.py > analysis_register16.txt
Input: register16_13710-14009.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Four primaries, each at 98.75% (alpha = 0.0125): indices floor(B*0.00625) = 62 and B-1-62 = 9937.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(13710, 14010))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register16_13710-14009.jsonl")):
        r = json.loads(line)
        by.setdefault(r["seed"], {})[r["cell"]] = r
    return by


def boot(d, alpha=0.0125):
    rng = random.Random(12345)
    n = len(d)
    stats = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    lo = math.floor(B * alpha / 2)
    return sum(d) / n, stats[lo], stats[B - 1 - lo]


def verdict(lo, hi):
    if lo > 0:
        return "DIFFERS (positive)"
    if hi < 0:
        return "DIFFERS (negative)"
    return "NOT DISTINGUISHED"


def contrast(by, metric, a, b):
    d = [by[s][a][metric] - by[s][b][metric] for s in SEEDS]
    mean, lo, hi = boot(d)
    return mean, lo, hi, verdict(lo, hi)


def mean(xs):
    return sum(xs) / len(xs)


def main():
    by = load()
    seeds = sorted(by)
    assert seeds == SEEDS, "seed set differs from the registration"
    print(f"Register 16: v6 baseline. Seeds 13710-14009, n = {len(seeds)}")
    primaries = [
        ("C1 novel viable per event, CANON - NONE", "novel_viable_per_event", "CANON", "NONE"),
        ("C2 viable per event, CANON - NONE", "viable_per_event", "CANON", "NONE"),
        ("C3 novel viable per event, SHUF - CANON", "novel_viable_per_event", "SHUF", "CANON"),
        ("C4 viable per event, SHUF - CANON", "viable_per_event", "SHUF", "CANON"),
    ]
    for label, metric, a, b in primaries:
        mean_d, lo, hi, v = contrast(by, metric, a, b)
        print(f"primary {label}: mean {mean_d:+.6f}, 98.75% CI [{lo:+.6f}, {hi:+.6f}]  {v}")

    print("")
    print("arm summaries (mean over seeds):")
    for arm in ["NONE", "CANON", "SHUF"]:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: events {mean([r['events'] for r in rows]):.1f}; "
              f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}")
    print("")
    print("checks:")
    ev_ne = sum(1 for s in seeds if by[s]["NONE"]["events"] != by[s]["CANON"]["events"] or by[s]["CANON"]["events"] != by[s]["SHUF"]["events"])
    print(f"  events identical across arms: runs that differ = {ev_ne} of {len(seeds)}")
    for arm in ["CANON", "SHUF"]:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: jumps per run {mean([r['jumps'] for r in rows]):.2f}; "
              f"gate steps per run {mean([r['gate_steps'] for r in rows]):.1f}; "
              f"mean flow length {mean([r['mean_flow_length'] for r in rows]):.3f}; "
              f"length-1 flows per run {mean([r['length1'] for r in rows]):.3f}; "
              f"runs with any jump {sum(1 for r in rows if r['jumps'] > 0)} of {len(rows)}")
    for arm in ["NONE", "CANON", "SHUF"]:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: novel viable per 1 000 steps {mean([r['novel_viable'] for r in rows]) / 20:.3f}")


if __name__ == "__main__":
    main()
