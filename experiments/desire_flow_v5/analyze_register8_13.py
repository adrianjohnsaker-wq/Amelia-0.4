"""Analyser for the sealed Programme 8-13 (REGISTER_8_13_PROGRAMME.md). Fixed before any run.
Usage: python3 analyze_register8_13.py > analysis_register8_13.txt
Inference: seed is the unit; paired by seed; percentile bootstrap over seeds, B = 10 000,
random.Random(12345). For a test at level alpha (two-sided), the interval is the sorted
bootstrap statistics at indices lo = floor(B*alpha/2) and hi = B - 1 - lo.
"""
import json
import math
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "R8": "register8_11410-11609.jsonl",
    "R9": "register9_11610-11909.jsonl",
    "R10": "register10_11910-12209.jsonl",
    "R11": "register11_12210-12509.jsonl",
    "R12": "register12_12510-12809.jsonl",
    "R13": "register13_12810-13109.jsonl",
}
B = 10000
DENSITY = {"d020": 0.2, "d040": 0.4, "d060": 0.6, "d080": 0.8, "d100": 1.0}


def load(reg):
    path = os.path.join(HERE, FILES[reg])
    if not os.path.exists(path):
        return None
    by = defaultdict(dict)
    for line in open(path):
        r = json.loads(line)
        by[r["seed"]][r["cell"]] = r
    return by


def idx(alpha):
    lo = math.floor(B * alpha / 2)
    return lo, B - 1 - lo


def boot(d, alpha):
    rng = random.Random(12345)
    n = len(d)
    mean = sum(d) / n
    stats = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    lo, hi = idx(alpha)
    return mean, stats[lo], stats[hi]


def paired(by, a, b, metric, seeds=None):
    out = []
    for s, cells in by.items():
        if a in cells and b in cells and (seeds is None or s in seeds):
            out.append(cells[a][metric] - cells[b][metric])
    return out


def fmt(mean, lo, hi, n, alpha):
    return f"mean {mean:+.5f}  {100 * (1 - alpha):.2f}% CI [{lo:+.5f}, {hi:+.5f}]  n = {n}"


def slope(xs, ys):
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - xm) ** 2 for x in xs)
    return sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / den


def describe(by, cells, metrics):
    for c in cells:
        rows = [cells_[c] for cells_ in by.values() if c in cells_]
        parts = []
        for m in metrics:
            vals = [r[m] for r in rows if r.get(m) is not None]
            parts.append(f"{m} {sum(vals) / len(vals):.5f}")
        print(f"  {c:8s} n={len(rows):4d}  " + "  ".join(parts))


def r8(by):
    print("R8 positive-flow features (primary: 6 contrasts vs D+, alpha = 0.05/6 each)")
    describe(by, ["D+", "D0", "Dm", "L"], ["novel_viable_per_event", "viable_per_event", "events_per_1k"])
    alpha = 0.05 / 6
    for v in ["D0", "Dm", "L"]:
        for m in ["novel_viable_per_event", "viable_per_event"]:
            d = paired(by, v, "D+", m)
            mean, lo, hi = boot(d, alpha)
            verdict = "DIFFERS" if (lo > 0 or hi < 0) else "NOT DISTINGUISHED"
            print(f"  {v} - D+ [{m}]: {fmt(mean, lo, hi, len(d), alpha)}  -> {verdict}")


def r9(by):
    print("R9 density family (primary: per-seed OLS slope on density, alpha = 0.025 each)")
    cells = list(DENSITY)
    describe(by, cells, ["novel_viable_per_event", "viable_per_event", "events_per_1k"])
    xs = [DENSITY[c] for c in cells]
    alpha = 0.025
    seeds = [s for s, cs in by.items() if all(c in cs for c in cells)]
    for m, want in [("novel_viable_per_event", "positive"), ("viable_per_event", "negative")]:
        sl = [slope(xs, [by[s][c][m] for c in cells]) for s in seeds]
        mean, lo, hi = boot(sl, alpha)
        ok = (lo > 0) if want == "positive" else (hi < 0)
        print(f"  slope {m}: {fmt(mean, lo, hi, len(sl), alpha)}  -> {'SUPPORTED' if ok else 'NOT SUPPORTED'} ({want})")


def r10(by):
    print("R10 recording (primary: 4 contrasts, alpha = 0.0125 each)")
    describe(by, ["none", "single", "incl"], ["novel_viable_per_event", "viable_per_event", "events_per_1k"])
    alpha = 0.0125
    for a, b, label in [("single", "none", "single - none"), ("incl", "single", "incl - single")]:
        for m in ["novel_viable_per_event", "viable_per_event"]:
            d = paired(by, a, b, m)
            mean, lo, hi = boot(d, alpha)
            verdict = "DIFFERS" if (lo > 0 or hi < 0) else "NOT DISTINGUISHED"
            print(f"  {label} [{m}]: {fmt(mean, lo, hi, len(d), alpha)}  -> {verdict}")


def r11(by):
    print("R11 refrain (primary: return rate cap - canon > 0; saturation uncap - cap > 0; alpha = 0.025 each)")
    describe(by, ["canon", "cap", "uncap"], ["return_rate", "saturation", "novel_viable_per_event", "viable_per_event"])
    alpha = 0.025
    d = paired(by, "cap", "canon", "return_rate")
    mean, lo, hi = boot(d, alpha)
    print(f"  return_rate cap - canon: {fmt(mean, lo, hi, len(d), alpha)}  -> {'SUPPORTED' if lo > 0 else 'NOT SUPPORTED'}")
    d = paired(by, "uncap", "cap", "saturation")
    mean, lo, hi = boot(d, alpha)
    print(f"  saturation uncap - cap: {fmt(mean, lo, hi, len(d), alpha)}  -> {'SUPPORTED' if lo > 0 else 'NOT SUPPORTED'}")


def r12(by):
    print("R12 residual subject (primary: faithfulness, alpha = 0.05; identity must be 0 mismatches)")
    seeds = [s for s, cs in by.items() if "res_on" in cs and "res_off" in cs]
    mism = sum(1 for s in seeds if by[s]["res_on"]["seq_digest"] != by[s]["res_off"]["seq_digest"])
    print(f"  identity: {len(seeds)} seeds, output mismatches with residual on = {mism}")
    r = [by[s]["res_on"]["resid_r"] for s in seeds if by[s]["res_on"]["resid_r"] is not None]
    mean, lo, hi = boot(r, 0.05)
    verdict = "FAITHFUL" if lo >= 0.8 else ("UNFAITHFUL" if hi < 0.5 else "UNRESOLVED")
    print(f"  faithfulness r: {fmt(mean, lo, hi, len(r), 0.05)}  -> {verdict}")


def r13(by):
    print("R13 in-degree control (primary: nvp RI - C1 and C5 - RI, alpha = 0.025 each)")
    describe(by, ["C1", "C5", "RI"], ["novel_viable_per_event", "viable_per_event"])
    alpha = 0.025
    d1 = paired(by, "RI", "C1", "novel_viable_per_event")
    m1, l1, h1 = boot(d1, alpha)
    d2 = paired(by, "C5", "RI", "novel_viable_per_event")
    m2, l2, h2 = boot(d2, alpha)
    print(f"  RI - C1 [nvp]: {fmt(m1, l1, h1, len(d1), alpha)}")
    print(f"  C5 - RI [nvp]: {fmt(m2, l2, h2, len(d2), alpha)}")
    if l1 > 0 and l2 <= 0 <= h2:
        verdict = "IN-DEGREE SUFFICIENT"
    elif l2 > 0:
        verdict = "BEYOND IN-DEGREE"
    else:
        verdict = "UNRESOLVED"
    print(f"  verdict: {verdict}")


if __name__ == "__main__":
    print("Programme 8-13 analysis (sealed analyser; seeds 11410-13109)")
    for reg, fn in [("R8", r8), ("R9", r9), ("R10", r10), ("R11", r11), ("R12", r12), ("R13", r13)]:
        by = load(reg)
        print()
        if by is None:
            print(f"{reg}: data file missing ({FILES[reg]})")
            continue
        fn(by)
