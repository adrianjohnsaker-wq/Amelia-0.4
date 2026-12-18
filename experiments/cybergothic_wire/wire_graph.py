"""WIRE-1 graph generators: degree-matched, Warp-closed rewirings of the canonical Numogram that control the syzygy edges.

Syzygy edges are the ten directed edges (z, 9 - z) (both directions of each of the five pairs).  The canonical graph contains all ten.
  closed        SOLAR-1's constrained swap chain (imported unchanged); breaks syzygy edges at random
  syz_kept      swap chain on the 19 non-syzygy edges only; all ten syzygy edges stay fixed
  syz_broken    swap chain that accepts only swaps that do not increase the syzygy-edge count, started from `closed`'s result, until none is left
All three keep the canonical in- and out-degree vector, the self loops, and no edge leaving the Warp {3, 6} for the rest (closed)."""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import graph_control as GC

SYZ = frozenset((z, 9 - z) for z in range(10))
CANON = GC.CANONICAL
WARP = GC.WARP


def n_syz(edges): return len(SYZ & frozenset(edges))


def _chain(edges, seed, tag, attempts, frozen, accept):
    rng = random.Random(GC.derived_seed(tag, seed))
    edges = set(edges)
    for _ in range(attempts):
        options = sorted(e for e in edges if e[0] != e[1] and e not in frozen)
        (a, b), (c, d) = rng.sample(options, 2)
        if a == c or b == d or a == d or c == b:
            continue
        new = {(a, d), (c, b)}
        if len(new) != 2 or new & edges: continue
        if any(x in WARP and y not in WARP for x, y in new): continue
        if any(x == y for x, y in new): continue
        cand = (edges - {(a, b), (c, d)}) | new
        if not accept(edges, cand): continue
        edges = cand
    return GC.validate(edges, 0)


def closed(seed): return GC.closed_graph(seed)[0]


def syz_kept(seed, attempts=8192):
    return _chain(CANON, seed, 'wire-syz-kept-v1', attempts, SYZ, lambda old, new: True)


def syz_broken(seed, attempts=16384):
    g = closed(seed)
    return _chain(g, seed, 'wire-syz-broken-v1', attempts, frozenset(), lambda old, new: n_syz(new) <= n_syz(old))


def build(arm, seed):
    return {'canonical': lambda s: CANON, 'closed': closed, 'syz_kept': syz_kept, 'syz_broken': syz_broken}[arm](seed)


if __name__ == '__main__':
    import statistics as st
    for arm in ('closed', 'syz_kept', 'syz_broken'):
        gs = [build(arm, s) for s in range(1, 257)]
        sy = [n_syz(g) for g in gs]; rep = [len(CANON - g) for g in gs]
        print(arm, 'syz edges mean %.2f min %d max %d' % (st.mean(sy), min(sy), max(sy)), 'canonical edges replaced mean %.1f' % st.mean(rep),
              'distinct', len({tuple(sorted(g)) for g in gs}))
