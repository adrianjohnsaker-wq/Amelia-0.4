"""Sealed analyser for Register 21 (REGISTER_21_LENGTH_MATCHED.md). Fixed before any run.
Usage: python3 analyze_register21.py > analysis_register21.txt
Input: register21_15210-15509.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Two primaries, each at 97.5% two-sided (alpha = 0.025): indices floor(B*0.0125) = 125 and B-1-125 = 9874.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(15210, 15510))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register21_15210-15509.jsonl")):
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
    print(f"Register 21: routing against a length-matched unrouted walk. Seeds 15210-15509, n = {len(seeds)}")

    primaries = [
        ("P1 novel viable per event, CANON - LEN", "novel_viable_per_event"),
        ("P2 viable per event, CANON - LEN", "viable_per_event"),
    ]
    for label, metric in primaries:
        d = [by[s]["CANON"][metric] - by[s]["LEN"][metric] for s in SEEDS]
        m, lo, hi = boot(d)
        print(f"primary {label}: mean {m:+.6f}, 97.5% CI [{lo:+.6f}, {hi:+.6f}]  {verdict(lo, hi)}")

    print("")
    print("arm summaries (mean over seeds):")
    for arm in ["CANON", "LEN"]:
        rows = [by[s][arm] for s in SEEDS]
        print(f"  {arm}: events {mean([r['events'] for r in rows]):.1f}; "
              f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}; "
              f"mean length {mean([r['mean_flow_length'] for r in rows]):.4f}")

    print("")
    print("checks and descriptive readings (not tested):")
    same_len = sum(1 for s in SEEDS if by[s]["CANON"]["mean_flow_length"] == by[s]["LEN"]["mean_flow_length"])
    print(f"  seeds where CANON and LEN have identical mean output length: {same_len} of {len(SEEDS)}")
    same_ev = sum(1 for s in SEEDS if by[s]["CANON"]["events"] == by[s]["LEN"]["events"])
    print(f"  seeds where the two arms have the same event count (same run): {same_ev} of {len(SEEDS)}")
    rows = [by[s]["CANON"] for s in SEEDS]
    print(f"  CANON: gate steps per run {mean([r['gate_steps'] for r in rows]):.1f}; "
          f"jumps per run {mean([r['jumps'] for r in rows]):.2f}; "
          f"length-1 flows per run {mean([r['length1'] for r in rows]):.3f}")
    for arm in ["CANON", "LEN"]:
        rows = [by[s][arm] for s in SEEDS]
        print(f"  {arm}: novel viable per 1 000 steps {mean([r['novel_viable'] for r in rows]) / 20:.3f}")


if __name__ == "__main__":
    main()
