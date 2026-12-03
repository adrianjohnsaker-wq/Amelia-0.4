"""Analysis of REGISTER_1_COMPLETE_GRAPH.md, exactly as registered. Usage: python3 analyze_register1.py FILE.jsonl"""
import json, random, sys
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
SESOI = 0.0004
def pe(c, s):
    r = by[s][c]; return r["novel_viable"] / r["events"]
def boot(vals):
    rng = random.Random(12345); n = len(vals)
    b = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return b[249], b[9749]
def contrast(a, b):
    d = [pe(a, s) - pe(b, s) for s in seeds]
    lo, hi = boot(d)
    return sum(d) / len(d), lo, hi
def verdict(m, lo, hi):
    if lo > 0: return "SUPPORTED (first cell beats second)"
    if hi < 0: return "REVERSED"
    if lo > -SESOI and hi < SESOI: return "EQUIVALENT at SESOI"
    return "INCONCLUSIVE"
print(f"seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), cells: {sorted(by[seeds[0]])}")
m, lo, hi = contrast("CC", "C7")
print(f"H1 CC - C7 (complete - open): {m:+.5f}  95% CI [{lo:+.5f}, {hi:+.5f}]  -> {verdict(m, lo, hi)}")
m, lo, hi = contrast("CC", "C1")
print(f"Secondary CC - C1 (complete - orange): {m:+.5f}  95% CI [{lo:+.5f}, {hi:+.5f}]  -> {verdict(m, lo, hi)}")
print("Descriptive:")
for c in ("C1", "C2", "C5", "C7", "CC"):
    v = lambda k: sum(by[s][c][k] for s in seeds) / len(seeds)
    ev = v("events")
    print(f"  {c}: nvp/event {v('novel_viable')/ev:.5f}  viable/event {v('viable')/ev:.4f}  distinct {v('distinct_outputs'):.0f}  "
          f"gate evals/routed step {v('gate_evaluations')/(3*ev):.2f}")
