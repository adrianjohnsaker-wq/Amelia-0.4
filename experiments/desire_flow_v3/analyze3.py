"""Pilot gates and confirmatory hypotheses for v3 (copy of analyze2.py logic). Usage: python3 analyze3.py runs.jsonl [pilot|confirm]"""
import json, random, sys
from collections import defaultdict

path, mode = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "confirm")
rows = [json.loads(l) for l in open(path)]
by = defaultdict(dict)
for r in rows:
    by[r["seed"]][(r["desire"], r["proc"])] = r
seeds = sorted(by)

def paired(f):
    vals = [v for v in (f(by[s]) for s in seeds) if v is not None]
    n = len(vals); m = sum(vals) / n
    rng = random.Random(12345)
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    lo, hi = boots[249], boots[9749]
    rng2 = random.Random(54321); obs = abs(m); hits = 0
    for _ in range(10000):
        s = sum(v if rng2.random() < 0.5 else -v for v in vals) / n
        hits += abs(s) >= obs - 1e-15
    return {"n": n, "mean": m, "ci95": [lo, hi], "p": (hits + 1) / 10001}

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0] * m; run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i])); adj[i] = run
    return adj

FULL, FLOW, SHUF, RAND = (True, "numogram"), (True, "none"), (True, "shuffled"), (True, "random")
def diff(a, b, key):
    return lambda d: (d[a][key] - d[b][key]) if d[a][key] is not None and d[b][key] is not None else None

if mode == "pilot":
    g = {
        "G1 processing changes viability (Full-flow, viable/event)": paired(diff(FULL, FLOW, "viable_per_event")),
        "G2 topology changes novelty (Full-shuffled, novel/event)": paired(diff(FULL, SHUF, "novel_per_event")),
        "G3 viable fractions in (0.05,0.95) for flow and Full":
            {"flow": sum(d[FLOW]["viable_per_event"] for d in by.values()) / len(by),
             "full": sum(d[FULL]["viable_per_event"] for d in by.values()) / len(by)},
        "G4 non-degenerate outputs (min distinct >= 50)": min(d[FULL]["distinct_outputs"] for d in by.values()),
        "G5 flow non-degenerate (min events >= 1000)": min(d[FLOW]["events"] for d in by.values()),
    }
    for k, v in g.items():
        print(k, json.dumps(v))
    gates = [
        g["G1 processing changes viability (Full-flow, viable/event)"]["ci95"][0] > 0 or g["G1 processing changes viability (Full-flow, viable/event)"]["ci95"][1] < 0,
        g["G2 topology changes novelty (Full-shuffled, novel/event)"]["ci95"][0] > 0 or g["G2 topology changes novelty (Full-shuffled, novel/event)"]["ci95"][1] < 0,
        0.05 < g["G3 viable fractions in (0.05,0.95) for flow and Full"]["flow"] < 0.95 and 0.05 < g["G3 viable fractions in (0.05,0.95) for flow and Full"]["full"] < 0.95,
        g["G4 non-degenerate outputs (min distinct >= 50)"] >= 50,
        g["G5 flow non-degenerate (min events >= 1000)"] >= 1000,
    ]
    print("ALL GATES PASS:", all(gates))
else:
    H = {
        "H1 processing effect (Full-flow): novel-viable/event": (diff(FULL, FLOW, "novel_viable_per_event"), ">"),
        "H2 specificity (Full-shuffled): novel-viable/event": (diff(FULL, SHUF, "novel_viable_per_event"), ">"),
        "H3 beyond random processing (Full-random): novel-viable/event": (diff(FULL, RAND, "novel_viable_per_event"), ">"),
        "H4 novelty (Full-flow): novel/event": (diff(FULL, FLOW, "novel_per_event"), ">"),
        "H5 viability cost (Full-flow): viable/event": (diff(FULL, FLOW, "viable_per_event"), "!="),
    }
    res = {k: (paired(f), d) for k, (f, d) in H.items()}
    adj = holm([res[k][0]["p"] for k in H])
    print(f"{'hypothesis':66s} {'mean':>10s} {'95% CI':>24s} {'p_holm':>8s}  verdict")
    for (k, (r, d)), pa in zip(res.items(), adj):
        lo, hi = r["ci95"]
        if d == ">":
            verdict = "SUPPORTED" if (pa < 0.05 and lo > 0) else ("REVERSED" if (pa < 0.05 and r["mean"] < 0) else "not supported")
        else:
            verdict = "SUPPORTED" if (pa < 0.05 and (lo > 0 or hi < 0)) else "not supported"
        print(f"{k:66s} {r['mean']:10.5f} {f'[{lo:.5f}, {hi:.5f}]':>24s} {pa:8.4f}  {verdict}")
    print("\nDescriptive by condition (means over seeds):")
    for c in [(False,"none"), (False,"numogram"), (True,"none"), (True,"numogram"), (True,"shuffled"), (True,"random")]:
        v = [by[s][c] for s in seeds]
        def mean_of(key):
            xs = [x[key] for x in v if x[key] is not None]
            return sum(xs) / len(xs) if xs else float("nan")
        print(f"desire={int(c[0])} proc={c[1]:9s} events/1k={mean_of('events_per_1k'):7.1f} viable/event={mean_of('viable_per_event'):.4f} novel/event={mean_of('novel_per_event'):.4f} novel-viable/event={mean_of('novel_viable_per_event'):.5f} distinct={mean_of('distinct_outputs'):7.1f}")
