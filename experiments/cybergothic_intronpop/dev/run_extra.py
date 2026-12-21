import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pop1_world as W
from concurrent.futures import ProcessPoolExecutor
def f(s): return W.run_seed(s, ('capA3', 'capS3'))
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(f, range(214099901, 214099941), chunksize=2))
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dev_extra_capdir.json'), 'w'))
import numpy as np
base = json.loads(__import__('lzma').decompress(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dev_214099901.json.xz'), 'rb').read()))
b = {r['seed']: r for r in base}
A = lambda arm, r: r['arms'][arm]['240']['active_lineage'] / 9
for arm in ('capA3', 'capS3'):
    d = np.array([A('s3', b[r['seed']]) - A(arm, r) for r in rows]); rng = np.random.default_rng(1)
    m = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
    print(arm, 'A3(s3) - A3(%s): %.2f [%.2f, %.2f]' % (arm, d.mean(), *np.percentile(m, [2.5, 97.5])), '| mean active-lineage per active founder %.2f' % np.mean([A(arm, r) for r in rows]))
