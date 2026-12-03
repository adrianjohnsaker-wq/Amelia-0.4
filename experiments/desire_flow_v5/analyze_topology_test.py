"""Analysis of TOPOLOGY_TEST.md, exactly as registered. Usage: python3 analyze_topology_test.py FILE.jsonl"""
import json, random, sys
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
SESOI = 0.0004
def pe(cell, s):
    r = by[s][cell]
    return r["novel_viable"] / r["events"]
def boot(vals):
    rng = random.Random(12345); n = len(vals)
    b = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return b[249], b[9749]
def contrast(a, b):
    d = [pe(a, s) - pe(b, s) for s in seeds]
    lo, hi = boot(d)
    return sum(d) / len(d), lo, hi
print(f"seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}), cells per seed: {sorted(by[seeds[0]])}")
m, lo, hi = contrast("C1", "C5")
print(f"H2 C1 - C5 (novel viable per event): {m:+.5f}  95% CI [{lo:+.5f}, {hi:+.5f}]")
if lo > 0:
    verdict = "SUPPORTED: Numogram-specific advantage over shuffled topology"
elif hi < 0:
    verdict = "REVERSED: shuffled topology does better"
elif lo > -SESOI and hi < SESOI:
    verdict = "EQUIVALENT at SESOI (+/-0.0004): no Numogram-specific effect of size >= SESOI at this precision"
else:
    verdict = "INCONCLUSIVE at this size"
print("Verdict:", verdict)
print("\nDescriptive (not tested):")
for a, b in (("C1", "C2"), ("C1", "C6"), ("C5", "C6")):
    m, lo, hi = contrast(a, b)
    print(f"  {a} - {b}: {m:+.5f}  [{lo:+.5f}, {hi:+.5f}]")
for c in ("C1", "C2", "C5", "C6"):
    print(f"  mean per event {c}: {sum(pe(c, s) for s in seeds)/len(seeds):.5f}")
