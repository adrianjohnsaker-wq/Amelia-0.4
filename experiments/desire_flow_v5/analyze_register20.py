"""Sealed analyser for Register 20 (REGISTER_20_PATH_MATCHED.md). Fixed before any run.
Usage: python3 analyze_register20.py > analysis_register20.txt
Input: register20_14910-15209.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Two primaries, each at 97.5% two-sided (alpha = 0.025): indices floor(B*0.0125) = 125 and B-1-125 = 9874.
Jump check: |mean jumps CANON - mean jumps SHUFP| <= 0.10 * mean jumps CANON.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(14910, 15210))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register20_14910-15209.jsonl")):
        r = json.loads(line)
        by.setdefault(r["seed"], {})[r["cell"]] = r
    return by


def boot(d, alpha=0.025):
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


def mean(xs):
    return sum(xs) / len(xs)


def main():
    by = load()
    seeds = sorted(by)
    assert seeds == SEEDS, "seed set differs from the registration"
    print(f"Register 20: CANON against path-matched SHUFP. Seeds 14910-15209, n = {len(seeds)}")

    primaries = [
        ("P1 novel viable per event, CANON - SHUFP", "novel_viable_per_event"),
        ("P2 viable per event, CANON - SHUFP", "viable_per_event"),
    ]
    for label, metric in primaries:
        d = [by[s]["CANON"][metric] - by[s]["SHUFP"][metric] for s in SEEDS]
        m, lo, hi = boot(d)
        print(f"primary {label}: mean {m:+.6f}, 97.5% CI [{lo:+.6f}, {hi:+.6f}]  {verdict(lo, hi)}")

    jc = mean([by[s]["CANON"]["jumps"] for s in SEEDS])
    js = mean([by[s]["SHUFP"]["jumps"] for s in SEEDS])
    passed = abs(jc - js) <= 0.10 * jc
    print("")
    print(f"jump check: CANON {jc:.2f} per run, SHUFP {js:.2f} per run; "
          f"difference {abs(jc - js) / jc:.1%} of CANON; {'PASSES' if passed else 'FAILS'} (tolerance 10%)")

    print("")
    print("arm summaries (mean over seeds):")
    for arm in ["CANON", "SHUFP"]:
        rows = [by[s][arm] for s in SEEDS]
        print(f"  {arm}: events {mean([r['events'] for r in rows]):.1f}; "
              f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}")
    print("")
    print("checks and descriptive readings (not tested):")
    for arm in ["CANON", "SHUFP"]:
        rows = [by[s][arm] for s in SEEDS]
        print(f"  {arm}: unreachable pairs {mean([r['unreachable_pairs'] for r in rows]):.2f}; "
              f"jumps per run {mean([r['jumps'] for r in rows]):.2f}; "
              f"runs with any jump {sum(1 for r in rows if r['jumps'] > 0)} of {len(rows)}; "
              f"gate steps per run {mean([r['gate_steps'] for r in rows]):.1f}; "
              f"mean flow length {mean([r['mean_flow_length'] for r in rows]):.3f}; "
              f"length-1 flows per run {mean([r['length1'] for r in rows]):.3f}")
    ev_same = sum(1 for s in SEEDS if by[s]["CANON"]["events"] == by[s]["SHUFP"]["events"])
    print(f"  seeds where CANON and SHUFP have the same event count: {ev_same} of {len(SEEDS)}")
    ratios = sorted(by[s]["SHUFP"]["jumps"] / by[s]["CANON"]["jumps"] for s in SEEDS if by[s]["CANON"]["jumps"] > 0)
    if ratios:
        print(f"  per-seed jump ratio SHUFP/CANON: median {ratios[len(ratios) // 2]:.3f}, "
              f"5th pct {ratios[int(0.05 * len(ratios))]:.3f}, 95th pct {ratios[int(0.95 * len(ratios))]:.3f}")


if __name__ == "__main__":
    main()
