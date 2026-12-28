import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ec_world as E
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(E.run_seed, range(219099901, 219099901 + n), chunksize=2))
rng = np.random.default_rng(5)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
g = lambda r, a, k: r['arms'][a]['240'][k]
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'n', n)
for k in ('living', 'entropy'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([g(r, a, k) for r in rows])) for a in E.ARMS))
print('extinct', {a: sum(g(r, a, 'living') == 0 for r in rows) for a in E.ARMS})
print('reinjections', ' | '.join('%s %.0f' % (a, np.mean([r['arms'][a]['ret']['reinjections'] for r in rows])) for a in E.ARMS))
print('same_share', {a: round(np.mean([r['arms'][a]['ret']['same_share'] for r in rows if r['arms'][a]['ret']['same_share'] is not None]), 3) for a in E.ARMS_B if a != 'cut'})
for k in ('living', 'entropy'):
    d = lambda a, b: np.array([g(r, a, k) - g(r, b, k) for r in rows], float)
    print(k, 'return effect silent %.2f [%.2f,%.2f]' % ci(d('sil_on', 'sil_cut')), '| active %.2f [%.2f,%.2f]' % ci(d('act_on', 'act_cut')), '| INTERACTION %.2f [%.2f,%.2f]' % ci(d('sil_on', 'sil_cut') - d('act_on', 'act_cut')))
    print('  silence with return %.2f [%.2f,%.2f]' % ci(d('sil_on', 'act_on')), '| without %.2f [%.2f,%.2f]' % ci(d('sil_cut', 'act_cut')))
    for a, b in (('random', 'natural'), ('scramble', 'natural'), ('living', 'natural'), ('same_fb', 'foreign_fb'), ('same_fb', 'natural'), ('foreign_fb', 'natural'), ('random', 'cut'), ('cut', 'natural')):
        print('  %-10s - %-10s %.3f [%.3f, %.3f]' % ((a, b) + ci(d(a, b))))
