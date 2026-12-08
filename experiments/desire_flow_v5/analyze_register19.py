"""Sealed analyser for Register 19 (REGISTER_19_FEEDBACK.md). Fixed before any run.
Usage: python3 analyze_register19.py > analysis_register19.txt
Input: register19_14610-14909.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Five contrasts, each at 99% two-sided (alpha = 0.01): indices floor(B*0.005) = 50 and B-1-50 = 9949.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(14610, 14910))
ARMS = ["ZERO", "FB", "ZSHUF", "FSHUF"]


def load():
    by = {}
    for line in open(os.path.join(HERE, "register19_14610-14909.jsonl")):
        r = json.loads(line)
        by.setdefault(r["seed"], {})[r["cell"]] = r
    return by


def boot(d, alpha=0.01):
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
    print(f"Register 19: v7 feedback. Seeds 14610-14909, n = {len(seeds)}")

    def diff(metric, a, b):
        return [by[s][a][metric] - by[s][b][metric] for s in SEEDS]

    primaries = [
        ("C1 events per run, FB - ZERO", diff("events", "FB", "ZERO")),
        ("C2 novel viable per run, FB - ZERO", diff("novel_viable", "FB", "ZERO")),
        ("C3 novel viable per event, FB - ZERO", diff("novel_viable_per_event", "FB", "ZERO")),
        ("C4 viable per event, FB - ZERO", diff("viable_per_event", "FB", "ZERO")),
        ("C5 events per run, (FB - ZERO) - (FSHUF - ZSHUF)",
         [(by[s]["FB"]["events"] - by[s]["ZERO"]["events"]) - (by[s]["FSHUF"]["events"] - by[s]["ZSHUF"]["events"]) for s in SEEDS]),
    ]
    for label, d in primaries:
        m, lo, hi = boot(d)
        print(f"primary {label}: mean {m:+.6f}, 99% CI [{lo:+.6f}, {hi:+.6f}]  {verdict(lo, hi)}")

    print("")
    print("arm summaries (mean over seeds):")
    for arm in ARMS:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: events {mean([r['events'] for r in rows]):.1f}; "
              f"event rate {mean([r['events'] for r in rows]) / 20000:.4f}; "
              f"viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}")

    print("")
    print("checks and descriptive readings (not tested):")
    for arm in ARMS:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: gate steps per run {mean([r['gate_steps'] for r in rows]):.1f}; "
              f"jumps per run {mean([r['jumps'] for r in rows]):.2f}; "
              f"runs with any jump {sum(1 for r in rows if r['jumps'] > 0)} of {len(rows)}; "
              f"mean flow length {mean([r['mean_flow_length'] for r in rows]):.3f}; "
              f"length-1 flows per run {mean([r['length1'] for r in rows]):.3f}; "
              f"unreachable pairs {mean([r['unreachable_pairs'] for r in rows]):.2f}")
    ev_same = sum(1 for s in seeds if by[s]["ZERO"]["events"] == by[s]["FB"]["events"])
    print(f"  seeds where ZERO and FB have the same event count: {ev_same} of {len(seeds)}")
    for arm in ARMS:
        rows = [by[s][arm] for s in seeds]
        print(f"  {arm}: novel viable per 1 000 steps {mean([r['novel_viable'] for r in rows]) / 20:.3f}")


if __name__ == "__main__":
    main()
