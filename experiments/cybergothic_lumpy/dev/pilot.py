import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import lm_world as M
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(M.run_seed, range(218099901, 218099901 + n), chunksize=2))
rng = np.random.default_rng(3)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
g = lambda r, a, k: r['arms'][a]['240'][k]
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'n', n)
for k in ('living', 'entropy', 'energy_sd', 'energy_max'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([g(r, a, k) for r in rows])) for a in M.ARMS))
    if k in ('living', 'entropy'):
        for a, b in (('smooth', 'rand1'), ('burst_all', 'smooth'), ('burst_one', 'rand1'), ('poor1', 'rand1'), ('rich1', 'rand1'), ('poor1', 'rich1')):
            print('   %-9s - %-7s %.3f [%.3f, %.3f]' % ((a, b) + ci(np.array([g(r, a, k) - g(r, b, k) for r in rows], float))))
for k in ('dispersed', 'events', 'largest_event', 'meltdown_deaths'):
    print(k, ' | '.join('%s %.1f' % (a, np.mean([r['arms'][a]['flow'][k] for r in rows])) for a in M.ARMS))
print('extinct', {a: sum(g(r, a, 'living') == 0 for r in rows) for a in M.ARMS})
