"""Diagnostic only: additive information bias (repository-style context_bias), not the registered rule."""
import sys, random, numpy as np
import preflight_peritem as P
import main_v3 as M
BIAS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
EPS = 0.25
def run_item_add(gates0, absorb, transient, rng, K, L, info):
    import DynamicNumogram as D
    zones = D.deep_zones(); gates = D.deep_gates(gates0)
    z = rng.choice(sorted(transient)); rows = []
    for t in range(L):
        D.evolve_trait_step(zones, gates, 0.88, 0.72, [0.0] * 10)
        act = {i: zones[i]["activation"] for i in range(10)}
        outs = [g for g in gates if int(g["source"]) == z]
        if not outs: break
        op = {id(g) for g in outs if act[z] > act[int(g["target"])]}
        clock = tuple(sorted(int(g["target"]) for g in outs if id(g) in op))
        w = [max(0.0, float(g["permeability"]) * (1.0 if id(g) in op else EPS) + BIAS * (1.0 if int(g["target"]) % K == info else 0.0)) for g in outs]
        r = rng.random() * sum(w); acc = 0.0; nxt = int(outs[-1]["target"])
        for g, ww in zip(outs, w):
            acc += ww
            if r < acc: nxt = int(g["target"]); break
        rows.append((z, clock, nxt, t)); z = nxt
        if z in absorb: return rows, t + 1
    return rows, None
P.run_item = run_item_add
P.EPS = EPS
import sys as _s
_s.argv = ["x"]
M.P = P
out = "/tmp/claude-0/-home-user-Amelia-0-4/02f8050a-faf1-5cab-a28b-f3c9d1e2feee/scratchpad/add_test.npz"
M.gen("orange", EPS, 0, 2000, out)
M.analyze("orange", EPS, 20, out.replace(".npz", ".json"), [out])
