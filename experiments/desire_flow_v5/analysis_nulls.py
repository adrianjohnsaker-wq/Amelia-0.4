"""Shared code for Registers 22–25 (sealed with REGISTER_22_25_NULLS_AND_VARIANTS.md).

Rows: one row per (seed, cell). Cells and their fields are defined in arm_row().
Seed is the unit. Percentile bootstrap over seeds, B = 10 000, random.Random(12345) for each interval.
Each primary is tested at 97.5% two-sided (alpha = 0.025): indices floor(B*0.0125) and B-1-floor(B*0.0125).
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
B = 10000


def arm_row(r, seed, reg, cell):
    """Build one row from a flow22.run_cfg result. Routed cells read the routed output; the controls read the
    length-matched controls built in the same run; STREAM and NOSTREAM read the two readback runs."""
    e = r["events"]
    if cell == "CANON":
        viable, novel_viable, distinct = r["viable"], r["novel_viable"], r["distinct_outputs"]
        mean_len, conn = r["mean_flow_length"], r["conn_canon"]
    elif cell == "WALK":
        viable, novel_viable, distinct = r["ctl_viable"], r["ctl_novel_viable"], r["ctl_distinct_outputs"]
        mean_len, conn = r["ctl_mean_length"], r["conn_walk"]
    elif cell == "UNI":
        viable, novel_viable, distinct = r["uni_viable"], r["uni_novel_viable"], r["uni_distinct_outputs"]
        mean_len, conn = r["uni_mean_length"], r["conn_uni"]
    elif cell in ("NOSTREAM", "STREAM"):
        viable, novel_viable, distinct = r["viable"], r["novel_viable"], r["distinct_outputs"]
        mean_len, conn = r["mean_flow_length"], r["conn_canon"]
    else:
        raise ValueError(cell)
    row = {
        "seed": seed, "register": reg, "cell": cell, "events": e,
        "viable": viable, "novel_viable": novel_viable, "distinct_outputs": distinct,
        "mean_flow_length": mean_len, "conn": conn,
        "viable_per_event": viable / e if e else None,
        "novel_viable_per_event": novel_viable / e if e else None,
        "conn_per_event": conn / e if e else None,
        "jumps": r["jumps"] if cell == "CANON" else 0,
        "rho": r.get("rho"), "digest": r["seq_digest"],
    }
    return row


def load(path):
    by = {}
    for line in open(path):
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


def diff_primary(by, seeds, a, b, metric):
    return [by[s][a][metric] - by[s][b][metric] for s in seeds]


def report_diff(label, by, seeds, a, b, metric):
    d = diff_primary(by, seeds, a, b, metric)
    m, lo, hi = boot(d)
    print(f"primary {label}: mean {m:+.6f}, 97.5% CI [{lo:+.6f}, {hi:+.6f}]  {verdict(lo, hi)}")


def report_summary(by, seeds, cells, metrics):
    for cell in cells:
        rows = [by[s][cell] for s in seeds]
        parts = [f"{m} {mean([r[m] for r in rows if r[m] is not None]):.5f}" for m in metrics]
        print(f"  {cell}: " + "; ".join(parts))
