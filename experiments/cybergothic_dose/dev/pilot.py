import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ds_world as D
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(D.run_seed, range(217099901, 217099901 + n), chunksize=2))
rng = np.random.default_rng(3)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
g = lambda r, a, k: r['arms'][a]['240'][k]
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'n', n)
for k in ('living', 'entropy'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([g(r, a, k) for r in rows])) for a in D.ARMS))
    for a, b in (('wide100', 'one100'), ('wide100', 'local100'), ('wide100', 'wide50'), ('wide200', 'wide100'), ('wide50', 'natural'), ('one100', 'natural'), ('one100', 'heatnone')):
        print('   %-8s - %-8s %.3f [%.3f, %.3f]' % ((a, b) + ci(np.array([g(r, a, k) - g(r, b, k) for r in rows], float))))
for k in ('released', 'dispersed', 'reconstituted', 'meltdown_deaths'):
    print(k, ' | '.join('%s %.1f' % (a, np.mean([r['arms'][a]['flow'][k] for r in rows])) for a in D.ARMS))
for k in ('energy', 'heat'):
    print(k + '@240', ' | '.join('%s %.1f' % (a, np.mean([g(r, a, k) for r in rows])) for a in D.ARMS))
print('extinct', {a: sum(g(r, a, 'living') == 0 for r in rows) for a in D.ARMS})
