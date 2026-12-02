"""Part 2 FEASIBILITY PROTOTYPE (design phase, not a registered run).

Purpose: check that the instrument can separate the conditions before registration.

Model: desire composes amalgamations by joining existing items at a gate junction.
  * Items are zone walks (tuples of zones), length 2..L_MAX.
  * On each desire event, a parent A is drawn by productivity weight w_A = 1 + uses(A).
  * A child B must begin at a zone reachable from A's last zone by a gate of the graph G.
    B is drawn from the feasible items, weighted by w_B * (1 + beta * adm(junction)).
    adm(junction) = 1 if the junction's semantic relation is syzygy or current (Numogram
    relational types), else 0. This is processing shaping composition.
  * C = A + B is the new amalgamation. It is novel if not already in the pool.
  * C is EMERGENT if a junction-created relation pattern (2-gram of consecutive edge
    relations, with the junction edge in it) does not occur in A or B.
  * The pool is capped at C_WS = 400 items (FIFO), as in NDAX-1's working-set cap.

Conditions:
  numogram   G = orange, kinds = Numogram, beta > 0
  none       G = orange, beta = 0 (flow alone composition)
  kind_scr   G = orange, kinds permuted across edges (semantics broken, degree kept), beta > 0
  topo_shuf  G = degree-preserving shuffle, kinds carried with edges, beta > 0
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import FullNumogram as F  # noqa: E402
import Numogram as NG  # noqa: E402

N = 10
L_MAX = 5
C_WS = 400
PARAMS = {"T": 20000, "b0": -1.0, "b1": 0.1, "lam": 0.02, "gam": 0.5, "beta": 2.0}
KINDS = ("syzygy", "current", "gate")


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def orange_edges():
    M = NG.MinimalBaseNumogram.TOPOLOGY_MASK
    return [(i, j) for i in range(N) for j in range(N) if M[i][j]]


def numogram_kinds(s, t):
    k = set()
    if t == F.syzygy_of(s):
        k.add("syzygy")
    if t == F.current_of(s):
        k.add("current")
    if t == F.gate_of(s):
        k.add("gate")
    return frozenset(k)


def shuffled_graph(seed, edges):
    """Degree-preserving double-edge swap of non-loop edges; kinds carried with edges."""
    rng = random.Random(seed * 104729 + 3)
    kinds = {e: numogram_kinds(*e) for e in edges}
    loops = [e for e in edges if e[0] == e[1]]
    rest = [list(e) for e in edges if e[0] != e[1]]
    present = set(edges)
    for _ in range(20 * len(rest)):
        a, b = rng.sample(range(len(rest)), 2)
        (i1, j1), (i2, j2) = rest[a], rest[b]
        if i1 == i2 or j1 == j2:
            continue
        n1, n2 = (i1, j2), (i2, j1)
        if n1[0] == n1[1] or n2[0] == n2[1] or n1 in present or n2 in present:
            continue
        present -= {(i1, j1), (i2, j2)}
        present |= {n1, n2}
        rest[a][1] = j2
        rest[b][1] = j1
    out_edges = [tuple(e) for e in rest] + loops
    # carry kinds with edge position: the kind of the k-th original edge goes to the k-th new edge
    orig = [e for e in edges if e[0] != e[1]]
    new_rest = [tuple(e) for e in rest]
    kind_map = {}
    for oe, ne in zip(orig, new_rest):
        kind_map[ne] = kinds[oe]
    for e in loops:
        kind_map[e] = kinds[e]
    return out_edges, kind_map


def type_scrambled(seed, edges):
    """Permute relation labels only among edges of the same admissibility class
    (adm = syzygy or current). Processing weights are identical to the Numogram's;
    only which relation type sits on which edge changes."""
    rng = random.Random(seed * 15485863 + 11)
    lab = {e: numogram_kinds(*e) for e in edges}
    adm = [e for e in edges if {"syzygy", "current"} & lab[e]]
    non = [e for e in edges if e not in set(adm)]
    for group in (adm, non):
        labels = [lab[e] for e in group]
        rng.shuffle(labels)
        for e, l in zip(group, labels):
            lab[e] = l
    return lab


RELATIONS = {"SC": ("syzygy", "current"), "CS": ("current", "syzygy"),
             "SG": ("syzygy", "gate"), "GS": ("gate", "syzygy")}


def relations_between(k1, k2):
    """Numogram relations (P3.22/P3.25: SC, CS, SG, GS) realised by two consecutive edge-label sets."""
    out = set()
    for name, (a, b) in RELATIONS.items():
        if a in k1 and b in k2:
            out.add(name)
    return frozenset(out)


def label(kset):
    return "+".join(sorted(kset)) if kset else "other"


def run(seed, condition, P=PARAMS):
    assert condition in ("numogram", "none", "type_scr", "topo_shuf")
    base = orange_edges()
    if condition == "topo_shuf":
        edges, kmap = shuffled_graph(seed, base)
    elif condition == "type_scr":
        edges, kmap = base, type_scrambled(seed, base)
    else:
        edges, kmap = base, {e: numogram_kinds(*e) for e in base}
    beta = 0.0 if condition == "none" else P["beta"]
    succ = {i: [] for i in range(N)}
    for i, j in edges:
        succ[i].append(j)

    rng = random.Random(seed * 7919 + 1)
    pool = [(z,) for z in range(N)]        # primitives: single zones
    weight = {w: 1.0 for w in pool}
    seen = set(pool)
    I = 0.0
    events = novel = emergent = 0
    jk_counts = {"adm": 0, "nonadm": 0}
    out_rel_counts = {"adm": 0, "nonadm": 0, "other": 0}
    emergent_items = set()
    global_rel = set()

    for _ in range(P["T"]):
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1
        items = pool[-C_WS:]
        if not items:
            continue
        wA = [weight[x] for x in items]
        A = items[_choose(rng, wA)]
        last = A[-1]
        cands, cw = [], []
        for B in items:
            if B[0] not in succ[last] or len(A) + len(B) > L_MAX:
                continue
            ks = kmap.get((last, B[0]), frozenset())
            adm = 1.0 if ({"syzygy", "current"} & ks) else 0.0
            cands.append(B)
            cw.append(weight[B] * (1.0 + beta * adm))
        if not cands:
            continue
        B = cands[_choose(rng, cw)]
        C = A + B
        weight[A] += 1.0
        weight[B] += 1.0
        I += P["gam"]
        if C in seen:
            continue
        seen.add(C)
        pool.append(C)
        weight[C] = 1.0
        if len(pool) > C_WS:
            old = pool.pop(0)  # FIFO on the full list; weights kept for reuse
        novel += 1
        # relation patterns of C; junction edge index = len(A)-1
        rels = [label(kmap.get((C[k], C[k + 1]), frozenset())) for k in range(len(C) - 1)]
        ja = len(A) - 1  # index of junction edge in rels
        pa = [label(kmap.get((A[k], A[k + 1]), frozenset())) for k in range(len(A) - 1)]
        pb = [label(kmap.get((B[k], B[k + 1]), frozenset())) for k in range(len(B) - 1)]
        parent_pats = set(zip(pa, pa[1:])) | set(zip(pb, pb[1:]))
        ksets = [kmap.get((C[k], C[k + 1]), frozenset()) for k in range(len(C) - 1)]
        # Numogram relations created at the junction (pairs touching the junction edge)
        junction_rel = set()
        if ja - 1 >= 0:
            junction_rel |= relations_between(ksets[ja - 1], ksets[ja])
        if ja + 1 < len(ksets):
            junction_rel |= relations_between(ksets[ja], ksets[ja + 1])
        parent_rel = set()
        for X in (A, B):
            xk = [kmap.get((X[k], X[k + 1]), frozenset()) for k in range(len(X) - 1)]
            for k in range(len(xk) - 1):
                parent_rel |= relations_between(xk[k], xk[k + 1])
        fresh = {r for r in junction_rel if r not in parent_rel and r not in global_rel}
        for k in range(len(ksets) - 1):
            global_rel |= relations_between(ksets[k], ksets[k + 1])
        if fresh:
            emergent += 1
            emergent_items.add(C)
        jlab = rels[ja]
        if jlab == "other":
            out_rel_counts["other"] += 1
        elif {"syzygy", "current"} & set(jlab.split("+")):
            out_rel_counts["adm"] += 1
        else:
            out_rel_counts["nonadm"] += 1
    per = 100000.0 / P["T"]
    return {
        "seed": seed, "condition": condition,
        "events_per_1e5": events * per,
        "novel_per_1e5": novel * per,
        "emergent_per_1e5": emergent * per,
        "emergent_frac": (emergent / novel) if novel else None,
        "junction_adm_frac": (out_rel_counts["adm"] / novel) if novel else None,
    }


def _choose(rng, weights):
    total = sum(weights)
    r = rng.random() * total
    acc = 0.0
    for j, w in enumerate(weights):
        acc += w
        if r < acc:
            return j
    return len(weights) - 1


if __name__ == "__main__":
    import time
    t0 = time.time()
    for seed in (8300, 8301):
        for cond in ("numogram", "none", "type_scr", "topo_shuf"):
            r = run(seed, cond)
            print(seed, cond, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("seed", "condition")})
    print("seconds", round(time.time() - t0, 1))
