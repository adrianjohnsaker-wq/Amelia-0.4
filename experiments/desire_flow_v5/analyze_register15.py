"""Sealed analyser for Register 15 (REGISTER_15_CANONICAL_STREAM.md). Fixed before any run.
Usage: python3 analyze_register15.py > analysis_register15.txt
Input: register15_13410-13709.jsonl (chunks joined in seed order).
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Two primaries, each at 97.5% (alpha = 0.025): indices floor(B*0.0125) = 125 and B-1-125 = 9874.
Pure Python (no torch import).
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000
N = 10
OUTER = (0, 3, 6, 9)
SEEDS = list(range(13410, 13710))


def load():
    by = {}
    for line in open(os.path.join(HERE, "register15_13410-13709.jsonl")):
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


def boot(d, alpha=0.025):
    rng = random.Random(12345)
    n = len(d)
    stats = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    lo = math.floor(B * alpha / 2)
    return sum(d) / n, stats[lo], stats[B - 1 - lo]


def finite(v):
    return [x for x in v if not math.isnan(x)]


def ratio(r):
    """Outer exit share over outer stream share. nan if either total is zero."""
    if r["S_total"] <= 0 or r["X_total"] <= 0 or r["S_outer"] <= 0:
        return float("nan")
    return (r["X_outer"] / r["X_total"]) / (r["S_outer"] / r["S_total"])


def main():
    by = load()
    seeds = sorted(by)
    assert seeds == SEEDS, "seed set differs from the registration"
    print(f"Register 15: canonical-gate stream, outer exits {OUTER}. Seeds 13410-13709, n = {len(seeds)}")

    # Primary A: readback of the stream into routing, Spearman across the 10 zones, stream arm.
    rho = finite([by[s]["stream"]["rho"] for s in seeds])
    mean, lo, hi = boot(rho)
    verdict_a = "SUPPORTED" if lo > 0 else ("REFUTED (interval below 0)" if hi < 0 else "NOT SUPPORTED")
    print(f"primary A: mean rho = {mean:+.5f}, 97.5% CI [{lo:+.5f}, {hi:+.5f}], seeds with finite rho = {len(rho)} of {len(seeds)}")
    print(f"verdict A: {verdict_a}")

    # Primary B: outer-exit ratio above the no-record baseline. Q = (X_outer/X_total) / (S_outer/S_total).
    # Contrast Q(stream) - Q(stream_none), paired by seed. Positive = readback above the record-free baseline.
    pairs = [(ratio(by[s]["stream"]), ratio(by[s]["stream_none"])) for s in seeds]
    d = [a - b for a, b in pairs if not (math.isnan(a) or math.isnan(b))]
    mean, lo, hi = boot(d)
    verdict_b = "SUPPORTED" if lo > 0 else ("REFUTED (interval below 0)" if hi < 0 else "NOT SUPPORTED")
    print(f"primary B: mean Q(stream) - Q(stream_none) = {mean:+.5f}, 97.5% CI [{lo:+.5f}, {hi:+.5f}], seeds = {len(d)} of {len(seeds)}")
    print(f"verdict B: {verdict_b}")

    # Checks.
    none_rows = [by[s]["stream_none"] for s in seeds]
    print(f"check stream_none: runs with routed outflow > 0 = {sum(1 for r in none_rows if sum(r['routed_out']) > 0)} of {len(none_rows)}; "
          f"runs with finite rho = {sum(1 for r in none_rows if not math.isnan(r['rho']))} of {len(none_rows)}")
    arr = [by[s]["stream"]["stream_arrivals"] for s in seeds]
    print(f"check stream arm: arrivals per run mean {sum(arr) / len(arr):.1f} (expected about 0.1 x 20 000 = 2 000)")
    ev_diff = sum(1 for s in seeds if by[s]["stream"]["events"] != by[s]["base"]["events"])
    print(f"check events: runs where stream and base event counts differ = {ev_diff} of {len(seeds)}")

    # Descriptive: the ratio against 1, and the stream against base.
    qa = finite([ratio(by[s]["stream"]) for s in seeds])
    mean, lo, hi = boot(qa)
    print(f"descriptive Q(stream) = outer exit share / outer stream share: mean {mean:.4f}, 97.5% CI [{lo:.4f}, {hi:.4f}] (1 = proportional)")
    qn = finite([ratio(by[s]["stream_none"]) for s in seeds])
    mean, lo, hi = boot(qn)
    print(f"descriptive Q(stream_none): mean {mean:.4f}, 97.5% CI [{lo:.4f}, {hi:.4f}]")
    for m in ["novel_viable_per_event", "viable_per_event"]:
        dd = [by[s]["stream"][m] - by[s]["base"][m] for s in seeds]
        mean, lo, hi = boot(dd)
        print(f"descriptive stream - base [{m}]: mean {mean:+.5f}, 97.5% CI [{lo:+.5f}, {hi:+.5f}]")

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
    tx = sum(X)
    print("descriptive pooled exit counts X by zone:", X)
    print("descriptive exit share by zone:", [round(x / tx, 4) for x in X])
    print("descriptive stream share by zone:", [round(v / sum(S), 4) for v in S])


if __name__ == "__main__":
    main()
