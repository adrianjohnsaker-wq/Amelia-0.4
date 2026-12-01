"""EXPLORATORY, POST HOC (after run 2). Null calibration on NEW isolated seeds (P 49001 + 2r, Q 49002 + 2r, r = 0..15),
not the test seeds. In isolated pairs the true coupling is zero, so a valid null should give a corrected gain of about zero.
Null A (cross): each target is paired with the partner of its own replicate and with the partners of the other replicates.
  The shared zone-by-time profile is kept; the specific pairing is broken.
Null B (circular): run 2's circular shifts of the partner, on the same seeds, for comparison.
Output: crossnull_b.json. Not part of the verdict; any null chosen from this must be tested on fresh seeds before use."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb_lib import cumulative, window_freqs, train_losses, LN2
import runb_isolated as I

HERE = os.path.dirname(os.path.abspath(__file__))
N_REP = 16
STREAMS = None


def gen_job(r):
    return I.run_isolated(49001 + 2 * r, 49002 + 2 * r)


def rows_gain(tT, zT, partners):
    tT = np.asarray(tT, float); zT = np.asarray(zT, int); n = len(zT)
    own = np.hstack([np.ones((n, 1)), window_freqs(cumulative(zT), np.arange(n))])
    part = []
    for tS, zS in partners:
        idx = np.searchsorted(np.asarray(tS, float), tT, side='left')
        part.append(window_freqs(cumulative(np.asarray(zS, int)), idx))
    part = np.stack(part)
    X = np.concatenate([np.broadcast_to(own, (len(partners), n, own.shape[1])), part], axis=2)
    l_joint = train_losses(X, zT)
    l_own = train_losses(own[None], zT)[0]
    return (l_own[None, :] - l_joint).mean(axis=1) / LN2


def job(args):
    r, direction, kind = args
    S = STREAMS
    if direction == 'forward':
        tT, zT = S[r]['tQ'], S[r]['zQ']; own_t, own_z = S[r]['tP'], S[r]['zP']
        others = [(S[s]['tP'], S[s]['zP']) for s in range(N_REP) if s != r]
    else:
        tT, zT = S[r]['tP'], S[r]['zP']; own_t, own_z = S[r]['tQ'], S[r]['zQ']
        others = [(S[s]['tQ'], S[s]['zQ']) for s in range(N_REP) if s != r]
    if kind == 'cross':
        partners = [(own_t, own_z)] + others
    else:
        nS = len(own_z)
        partners = [(own_t, own_z)] + [(own_t, np.roll(own_z, -int(round((s + 1) * nS / 21)))) for s in range(20)]
    g = rows_gain(tT, zT, partners)
    obs, sur = g[0], g[1:]
    return {'replicate': r, 'direction': direction, 'kind': kind,
            'corrected': float(obs - sur.mean()), 'flagged': bool(obs > sur.max()), 'observed': float(obs), 'null_mean': float(sur.mean())}


def summarise(rows):
    x = np.array([v['corrected'] for v in rows]); n = len(x); sd = x.std(ddof=1)
    return {'mean_corrected_bits': float(x.mean()), 't_vs_0': float(x.mean() / (sd / math.sqrt(n))),
            'positive_in': int((x > 0).sum()), 'flagged': int(sum(v['flagged'] for v in rows)), 'of': n}


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        STREAMS = list(ex.map(gen_job, range(N_REP)))
    jobs = [(r, d, k) for r in range(N_REP) for d in ('forward', 'reverse') for k in ('cross', 'circular')]
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(job, jobs))
    out = {'label': 'EXPLORATORY, POST HOC; null calibration on new isolated seeds (49001 + 2r, 49002 + 2r); not the verdict',
           'replicates': N_REP, 'rows': rows, 'summary': {}}
    for d in ('forward', 'reverse'):
        for k in ('cross', 'circular'):
            out['summary'][f'{d}_{k}'] = summarise([v for v in rows if v['direction'] == d and v['kind'] == k])
    with open(os.path.join(HERE, 'crossnull_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out['summary'], indent=1))
