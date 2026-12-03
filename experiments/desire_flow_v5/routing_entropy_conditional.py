"""Descriptive: concentration of the Numogram's routing conditional on the source zone (the input to each step).
Reports H(to | from) normalised by log of each source's allowed destinations, and the share of each source's
routing carried by its top-2 destinations. Consumed seeds; not a test."""
import math, sys
from collections import Counter, defaultdict
import flow5
captured = {}
_orig = flow5.make_system
def _cap(proc, seed, P):
    s = _orig(proc, seed, P); captured["s"] = s; return s
flow5.make_system = _cap
start, end = int(sys.argv[1]), int(sys.argv[2])
Hc, top2, live = [], [], []
per_source_totals = defaultdict(Counter)
for seed in range(start, end):
    flow5.run(seed, True, "orange")
    hist = captured["s"].transition_history
    by_src = defaultdict(Counter)
    for h in hist:
        by_src[h["from"]][h["to"]] += 1
        per_source_totals[h["from"]][h["to"]] += 1
    for src, c in by_src.items():
        n = sum(c.values()); k = len(c)
        if n < 5 or k < 2: continue
        Hc.append(-sum((v / n) * math.log(v / n) for v in c.values()) / math.log(k))
        top2.append(sum(sorted(c.values(), reverse=True)[:2]) / n)
        live.append(k)
print(f"seeds {start}-{end-1}; source-zone blocks with n>=5 and k>=2: {len(Hc)}")
print(f"conditional entropy H(to|from), normalised by log(k): mean {sum(Hc)/len(Hc):.3f}")
print(f"share of a source's routing on its top-2 destinations: mean {sum(top2)/len(top2):.3f}")
print(f"destinations per source: mean {sum(live)/len(live):.1f}")
print("pooled over seeds, per source zone: destinations used and top-2 share")
for src in sorted(per_source_totals):
    c = per_source_totals[src]; n = sum(c.values())
    t2 = sum(sorted(c.values(), reverse=True)[:2]) / n
    print(f"  zone {src}: {len(c)} destinations, top-2 share {t2:.2f}, n={n}")
