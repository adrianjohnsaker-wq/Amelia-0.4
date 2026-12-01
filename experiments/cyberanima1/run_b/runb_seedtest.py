"""EXPLORATORY, POST HOC (after run 2). Does the positive forward baseline of isolated pairs depend on the seeds of P and Q
being adjacent? Run 2 paired P = s and Q = s + 1 (adjacent). Here the same kind of isolated pair is run twice on NEW seeds:
  adjacent: P = 51001 + 2r, Q = 51002 + 2r
  far:      P = 51001 + 2r, Q = 61001 + 2r   (the same P, a Q whose seed is far away)
Both use run 2's circular null. Output: seedtest_b.json. Not part of the verdict."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb_lib import directional_gain
import runb_isolated as I

HERE = os.path.dirname(os.path.abspath(__file__))
N = 16


def job(args):
    r, kind = args
    sP = 51001 + 2 * r
    sQ = 51002 + 2 * r if kind == 'adjacent' else 61001 + 2 * r
    R = I.run_isolated(sP, sQ)
    f = directional_gain(R['tQ'], R['zQ'], R['tP'], R['zP'])
    b = directional_gain(R['tP'], R['zP'], R['tQ'], R['zQ'])
    return {'replicate': r, 'kind': kind, 'forward': f['corrected'], 'reverse': b['corrected']}


def summarise(xs):
    x = np.array(xs); n = len(x); sd = x.std(ddof=1)
    return {'mean': float(x.mean()), 't': float(x.mean() / (sd / math.sqrt(n))), 'positive_in': int((x > 0).sum()), 'n': n}


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(job, [(r, k) for r in range(N) for k in ('adjacent', 'far')]))
    out = {'label': 'EXPLORATORY, POST HOC; seed-adjacency test on new seeds; not the verdict', 'rows': rows, 'summary': {}}
    for k in ('adjacent', 'far'):
        sub = [r for r in rows if r['kind'] == k]
        out['summary'][k] = {'forward': summarise([r['forward'] for r in sub]), 'reverse': summarise([r['reverse'] for r in sub])}
    with open(os.path.join(HERE, 'seedtest_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out['summary'], indent=1))
