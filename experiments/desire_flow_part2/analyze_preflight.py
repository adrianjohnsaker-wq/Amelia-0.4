"""Per-item pre-flight diagnostics on saved walks. Usage: python3 analyze_preflight.py LABEL FILE [FILE ...]
Reports: walk-level screen (>=2 informative transitions), absorption-time quantiles, censoring at L=30,
I(info; clock | zone), M = I(info; next | zone, clock) (plug-in), self-transition rate, stratum effective n."""
import sys, math
from collections import Counter, defaultdict
import preflight_peritem as P

L = 30
label, files = sys.argv[1], sys.argv[2:]
items = []
for fn in files:
    for line in open(fn):
        i, info, a, rows = line.rstrip("\n").split("\t")
        parsed = []
        if rows:
            for r in rows.split(";"):
                z, c, n = r.split(",")
                parsed.append((int(z), tuple(int(x) for x in c.split("-")) if c else (), int(n)))
        items.append((int(i), int(info), None if a == "" else int(a), parsed))
N = len(items)
screen = sum(1 for _, _, _, rows in items if len(rows) >= 2) / N
absorbed = sorted(a for _, _, a, _ in items if a is not None)
cens = sum(1 for _, _, a, _ in items if a is None) / N
def q(xs, p):
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")
trip_iz = [(info, c, z) for _, info, _, rows in items for z, c, _ in rows]
trip_m = [(info, n, (z, c)) for _, info, _, rows in items for z, c, n in rows]
I_ic = P.cmi(trip_iz)
M = P.cmi(trip_m)
rows_all = [r for _, _, _, rows in items for r in rows]
selfrate = sum(1 for z, c, n in rows_all if n == z) / len(rows_all)
strata_items = defaultdict(set)
for i, info, _, rows in items:
    for z, c, n in rows:
        strata_items[(z, c)].add(i)
eff = sorted(len(v) for v in strata_items.values())
print(f"== {label}  N={N}  rows={len(rows_all)}")
print(f"  walk-level screen (>=2 informative transitions): {screen:.4f}   [threshold 0.90]")
print(f"  absorption time (absorbed walks, n={len(absorbed)}): 5%={q(absorbed,.05)} 25%={q(absorbed,.25)} median={q(absorbed,.5)} 75%={q(absorbed,.75)} 95%={q(absorbed,.95)}")
print(f"  censored at L={L}: {cens:.4f}")
print(f"  I(info; clock | zone) = {I_ic:.5f} bits   (H(info)=1 bit; gate < 0.2)")
print(f"  M = I(info; next | zone, clock) = {M:.5f} bits (plug-in)")
print(f"  self-transition rate = {selfrate:.4f}   (gate <= 0.50)")
print(f"  strata = {len(eff)};  item-level n: min={eff[0]} median={eff[len(eff)//2]} max={eff[-1]};  strata with n>=50: {sum(1 for x in eff if x>=50)}")
print("  strata below 50 items:", sorted((k, len(v)) for k, v in strata_items.items() if len(v) < 50))
