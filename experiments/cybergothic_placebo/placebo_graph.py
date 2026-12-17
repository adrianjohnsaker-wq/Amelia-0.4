"""PLACEBO-1 graph controls: one legal degree-preserving swap that leaves the Warp {3, 6} CLOSED.

The closed graph is SOLAR-1's own (graph_control.closed_graph, imported unchanged).  Two placebo swaps are defined on it.
Each performs exactly the operation `open_graph` performs (remove two gates, add the two exchanged gates, in- and out-degrees preserved,
loop set preserved) but the result has zero Warp exits, so any effect of `open` that is due to the swap itself, and not to the exit, shows up here.

  'outside'  : swap two gates (c,d), (e,f) whose sources are both outside the Warp -> (c,f), (e,d).      Touches no Warp-sourced gate.
  'entrance' : swap one gate entering the Warp (x,b), x outside, b in the Warp, with an outside-sourced gate (c,d), d outside the Warp
               -> (x,d), (c,b).  The Warp keeps the same number of entrances; one of them now comes from a different source.
               This matches the entrance-side change that the opening swap makes, without the exit.
"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cybergothic_solar'))
import graph_control as GC

WARP = GC.WARP


def placebo_options(edges, kind):
    original = GC.validate(edges, 0)
    opts = []
    if kind == 'outside':
        pool = sorted(e for e in original if e[0] not in WARP and e[0] != e[1])
        for i, (c, d) in enumerate(pool):
            for (e, f) in pool[i + 1:]:
                if c == e or d == f or c == f or e == d:
                    continue
                new = {(c, f), (e, d)}
                if len(new) == 2 and not new & original:
                    opts.append(((c, d), (e, f), frozenset((original - {(c, d), (e, f)}) | new)))
    elif kind == 'entrance':
        ent = sorted(e for e in original if e[0] not in WARP and e[1] in WARP)
        oth = sorted(e for e in original if e[0] not in WARP and e[1] not in WARP and e[0] != e[1])
        for (x, b) in ent:
            for (c, d) in oth:
                if x == c or b == d:
                    continue
                new = {(x, d), (c, b)}
                if len(new) == 2 and not new & original and x != d and c != b:
                    opts.append(((x, b), (c, d), frozenset((original - {(x, b), (c, d)}) | new)))
    else:
        raise ValueError(kind)
    return opts


def placebo_graph(edges, seed, kind):
    opts = placebo_options(edges, kind)
    if not opts:
        raise ValueError('no legal %s placebo swap for this graph' % kind)
    removed1, removed2, cand = random.Random(GC.derived_seed('warp-placebo-%s-swap-v1' % kind, seed)).choice(opts)
    GC.validate(cand, 0)
    return cand, {'candidate_swaps': len(opts), 'removed': [list(removed1), list(removed2)]}


def structural_audit(n=256, start=604000):
    out = {}
    for kind in ('outside', 'entrance'):
        cnt, ok, changed = [], 0, 0
        for seed in range(start, start + n):
            closed, _ = GC.closed_graph(seed)
            g, info = placebo_graph(closed, seed, kind)
            assert len(closed - g) == len(g - closed) == 2
            assert not GC.escape_edges(g) and GC.degree_vector(g) == GC.degree_vector(GC.CANONICAL)
            cnt.append(info['candidate_swaps'])
        out[kind] = dict(graphs=n, min_candidates=min(cnt), max_candidates=max(cnt), mean_candidates=sum(cnt) / n)
    return out


if __name__ == '__main__':
    import json
    print(json.dumps(structural_audit(), indent=1))
