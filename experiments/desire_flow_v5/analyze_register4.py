"""Analyser for REGISTER_4_COST.md, as registered. Usage: python3 analyze_register4.py FILE.jsonl

Cost per event = gate_evaluations / events (gate evaluations = out-degree of the current zone
at each routed step, summed; 3 routed steps per event).
Economy measure per seed and cell: E = 1000 * (nvp(cell) - nvp(C2)) / cost(cell), where
nvp = novel viable per event and C2 is the flow-alone cell (zero processing cost).
Primary: E(C1) - E(X) for X in {C7, CC}. Both comparisons use 97.5% bootstrap CIs over seeds
(10 000 resamples, random.Random(12345)). Claim supported if both CIs exclude 0 with E(C1) higher.
Claim refuted if either CI excludes 0 with E(C1) lower. Otherwise not resolved.
Secondary (descriptive): total (not marginal) nvp per 1000 gate evaluations, and viable per event.
"""
import json, random, sys
from collections import defaultdict
import numpy as np

rows = [json.loads(l) for l in open(sys.argv[1])]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][r["cell"]] = r
CELLS = ["C1", "C2", "C5", "C7", "CC"]
seeds = sorted(s for s in by if all(c in by[s] for c in CELLS))
n = len(seeds)

def nvp(c, s):
    r = by[s][c]; return r["novel_viable"] / r["events"]
def cost(c, s):
    r = by[s][c]; return r["gate_evaluations"] / r["events"]
def E(c):
    return np.array([1000 * (nvp(c, s) - nvp("C2", s)) / cost(c, s) for s in seeds])
def total_eff(c):
    return np.array([1000 * nvp(c, s) / cost(c, s) for s in seeds])

def boot_mean_ci(v):
    rng = random.Random(12345); v = np.asarray(v, float)
    means = sorted(float(np.mean([v[rng.randrange(n)] for _ in range(n)])) for _ in range(10000))
    return float(np.mean(v)), means[250], means[9749]

print(f"Seeds {seeds[0]}-{seeds[-1]} (n={n})")
for c in CELLS:
    print(f"  {c}: cost/event {np.mean([cost(c,s) for s in seeds]):.2f}  nvp/event {np.mean([nvp(c,s) for s in seeds]):.5f}  "
          f"viable/event {np.mean([by[s][c]['viable']/by[s][c]['events'] for s in seeds]):.4f}")
E1 = E("C1")
print(f"PRIMARY marginal economy E (novel viable gained per 1000 gate evaluations):")
print(f"  E(C1) mean {E1.mean():.3f}  E(C5) {E('C5').mean():.3f}  E(C7) {E('C7').mean():.3f}  E(CC) {E('CC').mean():.3f}")
verdicts = []
for X in ("C7", "CC"):
    m, lo, hi = boot_mean_ci(E1 - E(X))
    if lo > 0: v = "C1 more economical"
    elif hi < 0: v = "C1 LESS economical"
    else: v = "NOT RESOLVED"
    verdicts.append(v)
    print(f"  E(C1) - E({X}) = {m:+.3f}  97.5% CI [{lo:+.3f}, {hi:+.3f}]  -> {v}")
if verdicts == ["C1 more economical", "C1 more economical"]:
    print("ECONOMY CLAIM: SUPPORTED (sparse canonical topology is more economical than both open and complete)")
elif "C1 LESS economical" in verdicts:
    print("ECONOMY CLAIM: REFUTED (canonical topology is less economical than at least one comparator)")
else:
    print("ECONOMY CLAIM: NOT RESOLVED")
print("SECONDARY (descriptive): total nvp per 1000 gate evaluations, and E for C5")
for c in ("C1", "C5", "C7", "CC"):
    print(f"  {c}: total nvp per 1000 evals {total_eff(c).mean():.3f}")
print(f"  E(C5) - E(C1): {boot_mean_ci(E('C5') - E1)[0]:+.3f} (descriptive; shuffled vs canonical marginal economy)")
