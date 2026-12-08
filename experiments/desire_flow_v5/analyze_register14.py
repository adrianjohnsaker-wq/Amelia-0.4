"""Sealed analyser for Register 14 (REGISTER_14_EXTERNAL_STREAM.md). Fixed before any run.
Usage: python3 analyze_register14.py > analysis_register14.txt
Input: register14_13110-13409.jsonl (chunks joined in seed order).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
95% interval: sorted bootstrap statistics at indices 250 and 9749. Pure Python (no torch import).
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
N = 10
SEEDS = list(range(13110, 13410))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register14_13110-13409.jsonl")):
        r = json.loads(line)
        by.setdefault(r["seed"], {})[r["cell"]] = r
    return by


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def spearman(x, y):
    if len(set(x)) < 2 or len(set(y)) < 2:
        return float("nan")
    return pearson(ranks(x), ranks(y))


def boot(d):
    rng = random.Random(12345)
    n = len(d)
    stats = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    lo = math.floor(B * 0.05 / 2)
    return sum(d) / n, stats[lo], stats[B - 1 - lo]


def finite(v):
    return [x for x in v if not math.isnan(x)]


def main():
    by = load()
    seeds = sorted(by)
    assert seeds == SEEDS, "seed set differs from the registration"
    print(f"Register 14: external stream read back at exits. Seeds 13110-13409, n = {len(seeds)}")

    # Primary: per-run Spearman between stream outflow and routed outflow across the 10 zones.
    rho_all = [by[s]["stream"]["rho"] for s in seeds]
    rho = finite(rho_all)
    mean, lo, hi = boot(rho)
    if lo > 0:
        verdict = "SUPPORTED"
    elif hi < 0:
        verdict = "REFUTED (interval below 0)"
    else:
        verdict = "NOT SUPPORTED"
    print(f"primary: mean rho = {mean:+.5f}, 95% CI [{lo:+.5f}, {hi:+.5f}], seeds with finite rho = {len(rho)} of {len(seeds)}")
    print(f"verdict: {verdict}")

    # Check: with routing not recorded, no routed outflow is written and rho is undefined.
    none_rows = [by[s]["stream_none"] for s in seeds]
    print(f"check stream_none: runs with routed outflow > 0 = {sum(1 for r in none_rows if sum(r['routed_out']) > 0)} of {len(none_rows)}; "
          f"runs with finite rho = {sum(1 for r in none_rows if not math.isnan(r['rho']))} of {len(none_rows)}")
    arm_stream_arrivals = [by[s]["stream"]["stream_arrivals"] for s in seeds]
    print(f"check stream arm: stream arrivals per run mean {sum(arm_stream_arrivals) / len(seeds):.1f} "
          f"(expected about 0.1 x 20 000 = 2 000)")

    # Descriptive: effect of the stream on the registered per-event outcomes, paired by seed.
    for m in ["novel_viable_per_event", "viable_per_event"]:
        d = [by[s]["stream"][m] - by[s]["base"][m] for s in seeds]
        mean, lo, hi = boot(d)
        print(f"descriptive stream - base [{m}]: mean {mean:+.5f}, 95% CI [{lo:+.5f}, {hi:+.5f}]")

    # Descriptive: pooled outflows and exits by zone.
    S = [0.0] * N
    R = [0.0] * N
    X = [0] * N
    for s in seeds:
        r = by[s]["stream"]
        for z in range(N):
            S[z] += r["stream_out"][z]
            R[z] += r["routed_out"][z]
            X[z] += r["exit_counts"][z]
    print("descriptive pooled stream outflow S by zone:", [round(v) for v in S])
    print("descriptive pooled routed outflow R by zone:", [round(v) for v in R])
    print("descriptive routed outflow per unit of stream, R/S by zone:", [round(R[z] / S[z], 3) for z in range(N)])
    total_x = sum(X)
    print("descriptive pooled exit counts X by zone:", X)
    print("descriptive exit share by zone:", [round(x / total_x, 4) for x in X])

    # Descriptive: per-run Spearman between stream outflow and exit counts (readback at exits).
    sx = finite([spearman(by[s]["stream"]["stream_out"], by[s]["stream"]["exit_counts"]) for s in seeds])
    mean, lo, hi = boot(sx)
    print(f"descriptive rho(stream outflow, exit counts), per run: mean {mean:+.5f}, 95% CI [{lo:+.5f}, {hi:+.5f}], n = {len(sx)}")


if __name__ == "__main__":
    main()
