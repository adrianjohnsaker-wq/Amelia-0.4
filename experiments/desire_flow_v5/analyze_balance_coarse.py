"""Analysis of TESTS_BALANCE_AND_COARSE.md, exactly as registered. Usage: python3 analyze_balance_coarse.py FILE.jsonl"""
import json, random, sys
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
SESOI = 0.0004
def per_event(cell, s, key):
    r = by[s][cell]
    return r[key] / r["events"]
def boot(vals):
    rng = random.Random(12345); n = len(vals)
    b = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return b[249], b[9749]
def contrast(a, b, key):
    d = [per_event(a, s, key) - per_event(b, s, key) for s in seeds]
    lo, hi = boot(d)
    return sum(d) / len(d), lo, hi
def balance_verdict(m, lo, hi):
    if lo > 0: return "SUPPORTED"
    if hi < 0: return "REVERSED"
    if lo > -SESOI and hi < SESOI: return "EQUIVALENT at SESOI"
    return "INCONCLUSIVE"
def coarse_verdict(m, lo, hi):
    if lo > SESOI: return "ROBUST"
    if lo > 0 and m > 0: return "ATTENUATED"
    if hi < 0: return "REVERSED"
    return "GONE (CI includes 0)"
print(f"seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), cells: {sorted(by[seeds[0]])}")
print("\nTest 1: intermediate balance (exact novelty)")
for label, a, b in (("A1 L10 - C1 (balance vs orange)", "L10", "C1"), ("A2 L10 - C7 (balance vs open)", "L10", "C7")):
    m, lo, hi = contrast(a, b, "novel_viable")
    print(f"  {label}: {m:+.5f}  95% CI [{lo:+.5f}, {hi:+.5f}]  -> {balance_verdict(m, lo, hi)}")
print("\nTest 2: coarse novelty, open vs orange")
for label, key in (("B1 zone-set novelty (primary)", "novel_set_viable"), ("B2 gate-set novelty (secondary)", "novel_edge_viable"), ("reference exact novelty", "novel_viable")):
    m, lo, hi = contrast("C7", "C1", key)
    print(f"  {label}: {m:+.5f}  95% CI [{lo:+.5f}, {hi:+.5f}]  -> {coarse_verdict(m, lo, hi)}")
print("\nDescriptive (not tested)")
for c in ("C1", "L10", "L19", "C7"):
    v = lambda k: sum(by[s][c][k] for s in seeds) / len(seeds)
    ev = v("events")
    print(f"  {c}: viable/event {v('viable')/ev:.4f}  exact nvp/event {v('novel_viable')/ev:.5f}  "
          f"zone-set nvp/event {v('novel_set_viable')/ev:.5f}  gate-set nvp/event {v('novel_edge_viable')/ev:.5f}  "
          f"distinct {v('distinct_outputs'):.0f}  gates {v('gates_used_by_processing'):.1f}")
