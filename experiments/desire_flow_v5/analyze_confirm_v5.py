"""Confirmatory analysis under AMENDMENT_2: H0 and H1 (Holm), plus descriptives.
Usage: python3 analyze_confirm_v5.py runs.jsonl"""
import json
import random
import sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
seeds = sorted(by)
KEY = "novel_viable_per_1e5"


def boot_ci(vals):
    n = len(vals)
    rng = random.Random(12345)
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    return boots[249], boots[9749]


def perm_p(vals):
    n = len(vals)
    obs = abs(sum(vals) / n)
    rng = random.Random(54321)
    hits = 0
    for _ in range(10000):
        s = sum(v if rng.random() < 0.5 else -v for v in vals) / n
        hits += abs(s) >= obs - 1e-15
    return (hits + 1) / 10001


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    m = len(ps)
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


h0 = [by[s]["C2"][KEY] for s in seeds]
h1 = [by[s]["C1"][KEY] - by[s]["C2"][KEY] for s in seeds]
p0, p1 = perm_p(h0), perm_p(h1)
adj0, adj1 = holm([p0, p1])
lo0, hi0 = boot_ci(h0)
lo1, hi1 = boot_ci(h1)

print(f"confirmatory seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)})")
print(f"H0 flow productivity: C2 mean {sum(h0)/len(h0):.1f}  CI [{lo0:.1f}, {hi0:.1f}]  p_holm {adj0:.4f}  "
      f"-> {'SUPPORTED' if (adj0 < 0.05 and lo0 > 0) else 'not supported'}")
print(f"H1 processing effect: C1-C2 mean {sum(h1)/len(h1):.1f}  CI [{lo1:.1f}, {hi1:.1f}]  p_holm {adj1:.4f}  "
      f"-> {'SUPPORTED' if (adj1 < 0.05 and lo1 > 0) else ('REVERSED' if (adj1 < 0.05 and hi1 < 0) else 'not supported')}")

print("\nDescriptive (not tested):")
for cell in ("C1", "C2", "C3", "C4", "C5", "C6", "D1"):
    xs = [by[s][cell] for s in seeds]
    def m(key):
        v = [x[key] for x in xs if x[key] is not None]
        return sum(v) / len(v) if v else float("nan")
    ev = m("events_per_1k") * 100  # per 10^5 steps
    print(f"  {cell}: novel viable/1e5 {m(KEY):8.1f}  events/1e5 {ev:8.1f}  viable/event {m('viable_per_event'):.3f}  distinct {m('distinct_outputs'):6.1f}")
