"""Sealed analyser for Register 18 (REGISTER_18_DENSITY_V6.md). Fixed before any run.
Usage: python3 analyze_register18.py > analysis_register18.txt
Input: register18_14310-14609.jsonl (chunks joined in seed order). Pure Python (no torch import).
Seed is the unit. Per seed, OLS slope on density (five points) of novel viable per event and of viable
per event. Percentile bootstrap over seeds, B = 10 000, random.Random(12345). Two primaries at 97.5%
(alpha = 0.025): indices 125 and 9874.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
SEEDS = list(range(14310, 14610))
DENS = [0.2, 0.4, 0.6, 0.8, 1.0]
LABELS = ["D020", "D040", "D060", "D080", "D100"]


def load():
    by = {}
    for line in open(os.path.join(HERE, "register18_14310-14609.jsonl")):
        r = json.loads(line)
        by.setdefault(r["seed"], {})[r["cell"]] = r
    return by


def slope(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def boot(d, alpha=0.025):
    rng = random.Random(12345)
    n = len(d)
    stats = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    lo = math.floor(B * alpha / 2)
    return sum(d) / n, stats[lo], stats[B - 1 - lo]


def mean(xs):
    return sum(xs) / len(xs)


def main():
    by = load()
    seeds = sorted(by)
    assert seeds == SEEDS, "seed set differs from the registration"
    print(f"Register 18: density family (v6). Seeds 14310-14609, n = {len(seeds)}")

    nvp_slopes = [slope(DENS, [by[s][l]["novel_viable_per_event"] for l in LABELS]) for s in seeds]
    via_slopes = [slope(DENS, [by[s][l]["viable_per_event"] for l in LABELS]) for s in seeds]
    m1, lo1, hi1 = boot(nvp_slopes)
    m2, lo2, hi2 = boot(via_slopes)
    v1 = "SUPPORTED" if lo1 > 0 else "NOT SUPPORTED"
    v2 = "SUPPORTED" if hi2 < 0 else "NOT SUPPORTED"
    trade = "SUPPORTED" if (lo1 > 0 and hi2 < 0) else "NOT SUPPORTED"
    print(f"primary P1 slope of novel viable per event on density: mean {m1:+.5f}, 97.5% CI [{lo1:+.5f}, {hi1:+.5f}]  novelty rises: {v1}")
    print(f"primary P2 slope of viable per event on density: mean {m2:+.5f}, 97.5% CI [{lo2:+.5f}, {hi2:+.5f}]  viability falls: {v2}")
    print(f"trade across density (P1 and P2 both): {trade}")

    print("")
    print("arm summaries (mean over seeds):")
    for l, d in zip(LABELS, DENS):
        rows = [by[s][l] for s in seeds]
        print(f"  {l} (d={d}): viable/event {mean([r['viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/event {mean([r['novel_viable_per_event'] for r in rows]):.5f}; "
              f"novel viable/run {mean([r['novel_viable'] for r in rows]):.1f}; "
              f"distinct/run {mean([r['distinct_outputs'] for r in rows]):.1f}; "
              f"unreachable pairs {mean([r['unreachable_pairs'] for r in rows]):.2f}; "
              f"jumps/run {mean([r['jumps'] for r in rows]):.1f}; "
              f"flow length {mean([r['mean_flow_length'] for r in rows]):.3f}; "
              f"length-1 flows/run {mean([r['length1'] for r in rows]):.3f}")
    print("")
    ev = sum(1 for s in seeds if len({by[s][l]["events"] for l in LABELS}) > 1)
    print(f"checks: events identical across densities: runs that differ = {ev} of {len(seeds)}")
    print(f"        D100 has no unreachable pairs in {sum(1 for s in seeds if by[s]['D100']['unreachable_pairs'] == 0)} of {len(seeds)} runs")


if __name__ == "__main__":
    main()
