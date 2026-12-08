"""Sealed analyser for Register 17 (REGISTER_17_REACHABILITY_CONTROL.md). Fixed before any run.
Usage: python3 analyze_register17.py > analysis_register17.txt
Input: register17_14010-14309.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345).
Four primaries, each at 98.75% (alpha = 0.0125): indices 62 and 9937.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(14010, 14310))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register17_14010-14309.jsonl")):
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
    print(f"Register 17: reachability control (v6). Seeds 14010-14309, n = {len(seeds)}")
    primaries = [
        ("C5 novel viable per event, SHUFR - CANON", "novel_viable_per_event", "SHUFR", "CANON"),
        ("C6 viable per event, SHUFR - CANON", "viable_per_event", "SHUFR", "CANON"),
        ("C7 novel viable per event, SHUFR - SHUF", "novel_viable_per_event", "SHUFR", "SHUF"),
        ("C8 viable per event, SHUFR - SHUF", "viable_per_event", "SHUFR", "SHUF"),
    ]
    for label, metric, a, b in primaries:
        mean_d, lo, hi, v = contrast(by, metric, a, b)
        print(f"primary {label}: mean {mean_d:+.6f}, 98.75% CI [{lo:+.6f}, {hi:+.6f}]  {v}")

    print("")
    print("arm summaries (mean over seeds):")
    for arm in ["CANON", "SHUF", "SHUFR"]:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: events {mean([r['events'] for r in rows]):.1f}; "
              f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}")
    print("")
    print("checks and reachability:")
    ev = sum(1 for s in seeds if len({by[s][a]["events"] for a in ["CANON", "SHUF", "SHUFR"]}) > 1)
    print(f"  events identical across arms: runs that differ = {ev} of {len(seeds)}")
    for arm in ["CANON", "SHUF", "SHUFR"]:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: unreachable ordered pairs {mean([r['unreachable_pairs'] for r in rows]):.2f} "
              f"(min {min(r['unreachable_pairs'] for r in rows)}, max {max(r['unreachable_pairs'] for r in rows)}); "
              f"jumps per run {mean([r['jumps'] for r in rows]):.2f}; "
              f"runs with any jump {sum(1 for r in rows if r['jumps'] > 0)} of {len(rows)}; "
              f"mean flow length {mean([r['mean_flow_length'] for r in rows]):.3f}; "
              f"length-1 flows per run {mean([r['length1'] for r in rows]):.3f}")
    print("  reachability matched: runs where SHUFR unreachable pairs differ from CANON =",
          sum(1 for s in seeds if by[s]["SHUFR"]["unreachable_pairs"] != by[s]["CANON"]["unreachable_pairs"]), "of", len(seeds))


if __name__ == "__main__":
    main()
