"""Development pilot 2 (not registered): in the mosaic populations, what do the living agents of active-founder lineages hold at 240 units?  Classes as in channel_audit2 (C tail-like, I other closed
intron, P plain), counted separately for silent-founder and active-founder lineages, by share of silent founders.  Dev seeds 213099901 onward (the same 80 as pilot.py's first)."""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import pop_world as P, sel_world as S
from digit_world import parse_genome
from concurrent.futures import ProcessPoolExecutor
def has_intron(g): return any(kind == 'intron' for kind, *_ in parse_genome(g))
def one(args):
    seed, k = args
    w = S.create_world(seed); rank = {}
    for zone, ids in P.founders_by_zone(w).items():
        for r, i in enumerate(ids): rank[i] = r
    sil = set()
    for a in w.agents.values():
        s = rank[a.ident] < k
        if s: sil.add(a.ident)
        a.genome = a.genome + P.SEG[s]; a.history = [(a.genome, 0)]
    w.advance(until_time=240.)
    out = {}
    for a in w.agents.values():
        lin = 'S' if a.lineage in sil else 'A'
        cl = 'C' if re.search('60[0-9]{3,6}09', a.genome) else ('I' if has_intron(a.genome) else 'P')
        out[lin + cl] = out.get(lin + cl, 0) + 1
    return k, out
if __name__ == '__main__':
    n = int(sys.argv[1]); seeds = range(213099901, 213099901 + n)
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, [(s, k) for s in seeds for k in (0, 1, 2, 3, 4)], chunksize=2))
    for k in range(5):
        tot = {}
        for kk, o in res:
            if kk == k:
                for x, v in o.items(): tot[x] = tot.get(x, 0) + v
        print('silent founders %2d/36: ' % (9 * k) + ' | '.join('%s %.1f' % (x, tot.get(x, 0) / n) for x in ('SC', 'SI', 'SP', 'AC', 'AI', 'AP')))
