"""EXPLORATORY, POST HOC (run after run 2's test result was read; not part of the verdict).
An isolated pair: the same test seeds as run 2, with no deliveries in either direction. Tests whether the positive baseline of
the corrected forward gain (present in every mode of run 2) is a property of the engine's own streams, or comes from the
Q-to-P deliveries that run 2 kept in every mode (the pilot's deliver(P, cq) runs unconditionally).
  python3 runb_isolated.py -> isolated_b.json"""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb_lib import directional_gain

HERE = os.path.dirname(os.path.abspath(__file__))


def run_isolated(sP, sQ):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    for k in range(1, E.K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
    return {'tP': np.array(P.rec_t), 'zP': np.array(P.rec_z, dtype=np.int64),
            'tQ': np.array(Q.rec_t), 'zQ': np.array(Q.rec_z, dtype=np.int64)}


def replicate(r):
    sP, sQ = 47001 + 2 * r, 47002 + 2 * r
    R = run_isolated(sP, sQ)
    return {'replicate': r, 'forward': directional_gain(R['tQ'], R['zQ'], R['tP'], R['zP']),
            'reverse': directional_gain(R['tP'], R['zP'], R['tQ'], R['zQ'])}


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        reps = list(ex.map(replicate, range(E.TEST_REPS)))
    out = {'label': 'EXPLORATORY, POST HOC: an isolated pair (no deliveries either way), run 2 seeds; not part of the verdict',
           'seeds': 'P 47001 + 2r, Q 47002 + 2r, r = 0..31', 'replicates': reps}
    summary = {}
    for d in ('forward', 'reverse'):
        x = np.array([r[d]['corrected'] for r in reps]); n = len(x)
        sd = x.std(ddof=1)
        summary[d] = {'mean_corrected_bits': float(x.mean()), 'sd': float(sd), 't_vs_0': float(x.mean() / (sd / math.sqrt(n))),
                      'positive_in': int((x > 0).sum()), 'flagged': int(sum(r[d]['flagged'] for r in reps)), 'of': n}
    out['summary'] = summary
    with open(os.path.join(HERE, 'isolated_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(summary, indent=1))
