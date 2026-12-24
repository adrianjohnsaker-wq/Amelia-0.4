import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bm_world as B
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1])
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(B.run_seed, range(215099901, 215099901 + n), chunksize=2))
rng = np.random.default_rng(3)
def ci(x):
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(3000)]; return x.mean(), *np.percentile(m, [2.5, 97.5])
print('topology', os.environ.get('CG_TOPOLOGY', 'hybrid'), 'n', n)
for k in ('living', 'lineages', 'entropy', 'genomes', 'births', 'meltdowns', 'failed_prophecy', 'reinjected', 'salvaged'):
    print(k, ' | '.join('%s %.2f' % (a, np.mean([r['arms'][a]['240'][k] for r in rows])) for a in B.ARMS),
          '| cut-nat %.2f [%.2f, %.2f]' % ci(np.array([r['arms']['cut']['240'][k] - r['arms']['natural']['240'][k] for r in rows], float)),
          '| inert-nat %.2f [%.2f, %.2f]' % ci(np.array([r['arms']['inert']['240'][k] - r['arms']['natural']['240'][k] for r in rows], float)),
          '| nosalvage-nat %.2f [%.2f, %.2f]' % ci(np.array([r['arms']['nosalvage']['240'][k] - r['arms']['natural']['240'][k] for r in rows], float)),
          '| cutboth-cut %.2f [%.2f, %.2f]' % ci(np.array([r['arms']['cutboth']['240'][k] - r['arms']['cut']['240'][k] for r in rows], float)))
print('extinct', {a: sum(r['arms'][a]['240']['living'] == 0 for r in rows) for a in B.ARMS})
