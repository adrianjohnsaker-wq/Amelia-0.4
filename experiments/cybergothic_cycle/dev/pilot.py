import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import cy_world as C
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(C.run_seed, range(216099901, 216099901 + n), chunksize=2))
rng = np.random.default_rng(3)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'n', n)
for k in ('living', 'lineages', 'entropy'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([r['arms'][a]['240'][k] for r in rows])) for a in C.ARMS))
    for a in C.ARMS[1:]: print('   %-6s - natural %.2f [%.2f, %.2f]' % ((a,) + ci(np.array([r['arms'][a]['240'][k] - r['arms']['natural']['240'][k] for r in rows], float))))
print('extinct', {a: sum(r['arms'][a]['240']['living'] == 0 for r in rows) for a in C.ARMS})
for k in ('reinjections', 'hosts_per100', 'zones_per100', 'median_dwell'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([r['arms'][a]['disp'][k] for r in rows])) for a in C.ARMS))

for k in ('salvaged', 'released', 'dispersed', 'reconstituted', 'meltdown_deaths'):
    print(k, ' | '.join('%s %.1f' % (a, np.mean([r['arms'][a]['flow'][k] for r in rows])) for a in C.ARMS))
for k in ('energy', 'heat', 'pool'):
    print(k + '@240', ' | '.join('%s %.2f' % (a, np.mean([r['arms'][a]['240'][k] for r in rows])) for a in C.ARMS))
