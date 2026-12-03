"""Descriptive: normalised Shannon entropy of the Numogram's routing (edges and destination zones) per run.
Captures the processing system the v5 runner builds, using the runner's own code. Not a test; consumed seeds."""
import math, sys
from collections import Counter
import flow5
captured = {}
_orig = flow5.make_system
def _cap(proc, seed, P):
    s = _orig(proc, seed, P); captured["s"] = s; return s
flow5.make_system = _cap
def H(counts, k):
    n = sum(counts.values())
    if n == 0 or k <= 1: return 0.0
    return -sum((c / n) * math.log(c / n) for c in counts.values()) / math.log(k)
start, end = int(sys.argv[1]), int(sys.argv[2])
rows = []
for seed in range(start, end):
    r = flow5.run(seed, True, "orange")
    hist = captured["s"].transition_history
    edges = Counter((h["from"], h["to"]) for h in hist)
    dests = Counter(h["to"] for h in hist)
    rows.append((H(edges, 29), H(dests, 10), len(edges), r["novel_viable_per_event"] or 0.0))
n = len(rows)
print(f"seeds {start}-{end-1} (n={n})")
print(f"normalised edge entropy   (1 = uniform over 29 gates): {sum(x[0] for x in rows)/n:.3f}")
print(f"normalised destination entropy (1 = uniform over 10 zones): {sum(x[1] for x in rows)/n:.3f}")
print(f"distinct gates used per run: {sum(x[2] for x in rows)/n:.1f} of 29")
print(f"novel viable per event (same run): {sum(x[3] for x in rows)/n:.5f}")
