import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import geo_world as G
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(G.run_seed, range(219199901, 219199901 + n), chunksize=2))
rng = np.random.default_rng(5)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
g = lambda r, a, t, k: r['arms'][a][t][k]
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'frac', G.FRAC, 'n', n)
for t in ('pre1', 'post1', 'pre2', 'post2', '180', '240'):
    print(t, 'living', ' | '.join('%s %.1f' % (a, np.mean([g(r, a, t, 'living') for r in rows])) for a in G.ARMS))
for k in ('living', 'entropy'):
    print('240', k, ' | '.join('%s %.2f' % (a, np.mean([g(r, a, '240', k) for r in rows])) for a in G.ARMS))
print('extinct@240', {a: sum(g(r, a, '240', 'living') == 0 for r in rows) for a in G.ARMS})
print('extinct@post2', {a: sum(g(r, a, 'post2', 'living') == 0 for r in rows) for a in G.ARMS})
for k in ('living', 'entropy'):
    d = lambda a, b, t='240': np.array([g(r, a, t, k) - g(r, b, t, k) for r in rows], float)
    for a, b in (('natural', 'noshock'), ('natural', 'cut'), ('random', 'natural'), ('shockdead', 'random'), ('shockdead', 'natural'), ('shocksurv', 'random'), ('held', 'natural'), ('held', 'random')):
        print(' ', k, '%-10s - %-10s %.3f [%.3f, %.3f]' % ((a, b) + ci(d(a, b))))
