"""Part 2 per-item pre-flight (design phase). Substrates: 'orange' (primary; absorbing {3,6}),
'warp_open' (secondary; irreducible). Each item: fresh CCRU dynamic state, start zone uniform over
transient zones, info uniform over K classes (constant within item), walk of at most L steps,
truncated at first entry into the absorbing set (entry transition kept)."""
import math, random, sys
from collections import Counter, defaultdict
import FullNumogram as F, DynamicNumogram as D

EPS = 0.25
def substrate(name):
    if name == "orange":
        return F.FULL_NUMOGRAM_GATES, {3, 6}
    if name == "warp_open":
        return D.warp_open_gates(), set()
    raise ValueError(name)

def run_item(gates0, absorb, transient, rng, K, L, info):
    zones = D.deep_zones(); gates = D.deep_gates(gates0)
    z = rng.choice(sorted(transient))
    rows = []
    for t in range(L):
        D.evolve_trait_step(zones, gates, 0.88, 0.72, [0.0] * 10)
        act = {i: zones[i]["activation"] for i in range(10)}
        outs = [g for g in gates if int(g["source"]) == z]
        if not outs:
            break
        op = {id(g) for g in outs if act[z] > act[int(g["target"])]}
        clock = tuple(sorted(int(g["target"]) for g in outs if id(g) in op))
        w = [float(g["permeability"]) * (1.0 if id(g) in op else EPS) * (1.0 + (1.0 if int(g["target"]) % K == info else 0.0)) for g in outs]
        r = rng.random() * sum(w); acc = 0.0; nxt = int(outs[-1]["target"])
        for g, ww in zip(outs, w):
            acc += ww
            if r < acc:
                nxt = int(g["target"]); break
        rows.append((z, clock, nxt, t))
        z = nxt
        if z in absorb:
            return rows, t + 1          # truncated: entry transition kept
    return rows, None                   # did not absorb within L

def sample(name, K, L, N, seed):
    gates0, absorb = substrate(name)
    allz = set(range(10))
    transient = allz - absorb
    rng = random.Random(seed)
    items = []
    for i in range(N):
        info = rng.randrange(K)
        rows, absorb_t = run_item(gates0, absorb, transient, rng, K, L, info)
        items.append((i, info, rows, absorb_t))
    return items

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)

def cmi(triples):
    by = defaultdict(Counter)
    for x, y, s in triples:
        by[s][(x, y)] += 1
    tot = sum(sum(c.values()) for c in by.values())
    I = 0.0
    for s, c in by.items():
        ns = sum(c.values()); px = Counter(); py = Counter()
        for (x, y), v in c.items():
            px[x] += v; py[y] += v
        for (x, y), v in c.items():
            I += (ns / tot) * (v / ns) * math.log2((v / ns) / ((px[x] / ns) * (py[y] / ns)))
    return I

if __name__ == "__main__":
    name, K, L, N, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    items = sample(name, K, L, N, seed)
    absorbed = [a for _, _, _, a in items if a is not None]
    print(f"{name} K={K} L={L} N={N}: absorbed {len(absorbed)}/{N} ({len(absorbed)/N:.2%}); "
          f"median absorption time {sorted(absorbed)[len(absorbed)//2] if absorbed else 'n/a'}")
    trip = []; itm = defaultdict(set); selfs = []
    for i, info, rows, a in items:
        for z, clock, nxt, t in rows:
            trip.append((info, nxt, (z, clock)))
            itm[(z, clock)].add(i)
            selfs.append(nxt == z)
    I_ic = cmi([(info, clock, z) for i, info, rows, a in items for z, clock, nxt, t in rows])
    M = cmi(trip)
    strata = Counter((z, c) for i, info, rows, a in items for z, c, nxt, t in rows)
    eff = {k: len(v) for k, v in itm.items()}
    print(f"  I(info; clock | zone) = {I_ic:.5f} bits")
    print(f"  M = I(info; next | zone, clock) = {M:.5f} bits (plug-in)")
    print(f"  self-transition rate = {sum(selfs)/len(selfs):.3f}")
    print(f"  strata = {len(strata)}; strata with >= 50 items: {sum(1 for v in eff.values() if v >= 50)}")
    print(f"  items per stratum (min, median, max) = {min(eff.values())}, {sorted(eff.values())[len(eff)//2]}, {max(eff.values())}")
