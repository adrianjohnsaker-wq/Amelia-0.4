"""Pilot gates (G1-G5) and confirmatory hypotheses (A-F). Usage: python3 analyze.py runs.jsonl [pilot|confirm]"""
import json, random, sys, math
from collections import defaultdict

path, mode = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "confirm")
rows = [json.loads(l) for l in open(path)]
by = defaultdict(dict)  # seed -> cell -> row
for r in rows:
    by[r["seed"]][(r["desire"], r["mode"])] = r
seeds = sorted(by)

def diff_vals(f):
    out = []
    for s in seeds:
        v = f(by[s])
        if v is not None:
            out.append(v)
    return out

def ci(vals, B=10000, rng=random.Random(12345)):
    n = len(vals); m = sum(vals) / n
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return m, boots[int(0.025 * B)], boots[int(0.975 * B)]

def pval(vals, B=10000, rng=random.Random(54321)):
    """Two-sided sign-flip permutation test on paired differences."""
    obs = abs(sum(vals) / len(vals)); n = len(vals); hits = 0
    for _ in range(B):
        s = sum(v if rng.random() < 0.5 else -v for v in vals) / n
        if abs(s) >= obs - 1e-15:
            hits += 1
    return (hits + 1) / (B + 1)

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0] * m; run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i])); adj[i] = run
    return adj

def get(c, key):
    return lambda d: (d[c][key] if d[c][key] is not None else None) if c in d else None

def paired(f):
    vals = diff_vals(f)
    m, lo, hi = ci(vals)
    return {"n": len(vals), "mean": m, "ci95": [lo, hi], "p": pval(vals)}

ON_E, ON_U, ON_S = (True, "engine"), (True, "uniform"), (True, "shuffled")
OFF_E, OFF_U = (False, "engine"), (False, "uniform")
CR, YD, EM = "creative_rate_per_1k", "yield_matched", "emit_rate_per_1k"

def contrast(cell_a, cell_b, key):
    return lambda d: d[cell_a][key] - d[cell_b][key] if (cell_a in d and cell_b in d and d[cell_a][key] is not None and d[cell_b][key] is not None) else None

if mode == "pilot":
    G = {
        "G1 numogram bites on yield (on: engine-uniform)": paired(contrast(ON_E, ON_U, YD)),
        "G2 desire bites on flow (engine: on-off)": paired(lambda d: d[ON_E][EM] - d[OFF_E][EM]),
        "G3 structure control differs (on: engine-shuffled, yield)": paired(contrast(ON_E, ON_S, YD)),
    }
    maxdistinct = max(r["distinct_concepts"] for r in rows)
    excluded = sum(1 for r in rows if r["yield_matched"] is None)
    G["G4 no saturation (max distinct < 9000)"] = {"max_distinct": maxdistinct, "pass": maxdistinct < 9000}
    G["G5 matched count reached (excluded runs)"] = {"excluded": excluded, "pass": excluded == 0}
    for k, v in G.items():
        print(k, json.dumps(v))
    gates = []
    for k in ("G1 numogram bites on yield (on: engine-uniform)", "G2 desire bites on flow (engine: on-off)", "G3 structure control differs (on: engine-shuffled, yield)"):
        gates.append(G[k]["ci95"][0] > 0 or G[k]["ci95"][1] < 0)
    gates.append(G["G4 no saturation (max distinct < 9000)"]["pass"])
    gates.append(G["G5 matched count reached (excluded runs)"]["pass"])
    print("ALL GATES PASS:", all(gates))
else:
    H = {
        "A aim: (on,eng)-(off,uni) creative rate": (contrast(ON_E, OFF_U, CR), ">"),
        "B desire given numogram: (on,eng)-(off,eng) creative rate": (contrast(ON_E, OFF_E, CR), ">"),
        "C numogram given desire: (on,eng)-(on,uni) creative rate": (contrast(ON_E, ON_U, CR), ">"),
        "D originality: (on,eng)-(on,uni) yield": (contrast(ON_E, ON_U, YD), ">"),
        "E specificity: (on,eng)-(on,shuf) creative rate": (contrast(ON_E, ON_S, CR), ">"),
        "F interaction: [(on,eng)-(on,uni)] - [(off,eng)-(off,uni)] creative rate":
            (lambda d: (d[ON_E][CR] - d[ON_U][CR]) - (d[OFF_E][CR] - d[OFF_U][CR]), "!="),
    }
    res = {}
    for k, (f, direction) in H.items():
        res[k] = (paired(f), direction)
    ps = [res[k][0]["p"] for k in H]
    adj = holm(ps)
    print(f"{'hypothesis':78s} {'mean':>10s} {'95% CI':>26s} {'p_holm':>8s}  verdict")
    for (k, (r, d)), pa in zip(res.items(), adj):
        lo, hi = r["ci95"]
        if d == ">":
            supported = pa < 0.05 and lo > 0
        else:
            supported = pa < 0.05 and (lo > 0 or hi < 0)
        reversed_ = (d == ">" and r["mean"] < 0 and pa < 0.05)
        verdict = "SUPPORTED" if supported else ("REVERSED" if reversed_ else "not supported")
        print(f"{k:78s} {r['mean']:10.3f} {f'[{lo:.3f}, {hi:.3f}]':>26s} {pa:8.4f}  {verdict}")
    # descriptive: flow and matched yield per cell
    print()
    for c in [OFF_E, OFF_U, (False, "shuffled"), ON_E, ON_U, ON_S]:
        vals = [by[s][c] for s in seeds if c in by[s]]
        cr = sum(v[CR] for v in vals) / len(vals)
        yd = sum(v[YD] for v in vals if v[YD] is not None) / max(1, sum(1 for v in vals if v[YD] is not None))
        em = sum(v[EM] for v in vals) / len(vals)
        print(f"cell desire={int(c[0])} mode={c[1]:9s} creative/1k={cr:8.1f}  yield={yd:.4f}  emit/1k={em:7.1f}  n={len(vals)}")
