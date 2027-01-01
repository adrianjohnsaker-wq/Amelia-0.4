import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import geo_ac as G
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(G.run_seed, range(219199901, 219199901 + n), chunksize=2))
rng = np.random.default_rng(5)
def ci(x):
    if len(x) == 0: return float('nan'), float('nan'), float('nan')
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
g = lambda r, a, t, k: r['arms'][a][t][k]
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'frac', G.FRAC, 'n', n)
print('PART A  mean living / entropy by time')
for a in G.ARMS_A:
    print(' %-10s' % a, ' '.join('%s:%.1f/%.2f' % (t, np.mean([g(r, a, t, 'living') for r in rows]), np.mean([g(r, a, t, 'entropy') for r in rows])) for t in ('60', '61', '120', '180', '240', '300', '420', '540', '600')))
for k in ('living', 'entropy', 'genomes', 'mean_len'):
    for t in ('240', '420', '600'):
        d = np.array([g(r, 'shock', t, k) - g(r, 'noshock', t, k) for r in rows], float)
        print('  shock - noshock %-8s t=%s %.3f [%.3f, %.3f]' % ((k, t) + ci(d)))
print('  extinct@600', {a: sum(g(r, a, '600', 'living') == 0 for r in rows) for a in G.ARMS_A})
zs = lambda a, t: np.mean([np.array(g(r, a, t, 'zones')) / max(1, g(r, a, t, 'living')) for r in rows], 0).round(3)
print('  zone share t=600 noshock', zs('noshock', '600')); print('  zone share t=600 shock  ', zs('shock', '600'))
print('PART C  eligible (every stratum >= GEO_KILL) n, class size, killed')
for name in G.STRATA:
    el = [r for r in rows if r['arms'][name]['eligible']]
    print(' %-8s eligible %d  class %.1f killed %.2f' % (name, len(el), np.mean([r['arms'][name]['class_size'] for r in rows]), np.mean([r['arms'][name]['killed'] for r in el]) if el else 0))
    for k in ('living', 'entropy'):
        for t in ('120', '240', '420', '600'):
            d = np.array([g(r, name, t, k) - g(r, 'r_' + name, t, k) for r in el], float)
            print('    %s minus r_%s  %-8s t=%s %.3f [%.3f, %.3f]' % ((name, name, k, t) + ci(d)))
