"""EXPLORATORY POWER LOOK, POST HOC (after run 2). Live and uncued, at the engine's own dose (1) and at 8 copies per delivered
corpse (8), on NEW seeds (52001 + 2r, 52002 + 2r; r = 0..15). Forward and reverse, with run 2's circular null. Reports the
live-minus-uncued contrast and the replicates needed for 80% power (one-sided alpha 0.05). Output: dose8_look_b.json.
Not part of the verdict, and the dose for any registered run must be fixed before that run, not chosen from this look."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb_lib import directional_gain

HERE = os.path.dirname(os.path.abspath(__file__))
N = 16


def deliver_dose(w, batch, dose):
    for zone, genome in batch:
        for _ in range(dose):
            w.corpse(zone, genome, 0, 'import')


def run_dose(sP, sQ, mode, dose):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    iP = iQ = 0
    for k in range(1, E.K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        cp, iP = E.own_corpses(P, iP)
        cq, iQ = E.own_corpses(Q, iQ)
        deliver_dose(P, cq, dose)
        if mode == 'live':
            deliver_dose(Q, cp, dose)
    return {'tP': np.array(P.rec_t), 'zP': np.array(P.rec_z, dtype=np.int64),
            'tQ': np.array(Q.rec_t), 'zQ': np.array(Q.rec_z, dtype=np.int64)}


def job(args):
    r, dose, mode = args
    R = run_dose(52001 + 2 * r, 52002 + 2 * r, mode, dose)
    f = directional_gain(R['tQ'], R['zQ'], R['tP'], R['zP'])['corrected']
    b = directional_gain(R['tP'], R['zP'], R['tQ'], R['zQ'])['corrected']
    return {'replicate': r, 'dose': dose, 'mode': mode, 'forward': f, 'reverse': b}


def power_block(vals_live, vals_unc):
    d = np.array(vals_live) - np.array(vals_unc)
    n = len(d); mu = d.mean(); sd = d.std(ddof=1)
    need = None
    if mu > 0:
        need = math.ceil(((1.645 + 0.8416) * sd / mu) ** 2)
    return {'mean_difference': float(mu), 'sd_difference': float(sd), 't': float(mu / (sd / math.sqrt(n))),
            'live_higher_in': int((d > 0).sum()), 'n': n, 'replicates_for_80pct_power': need}


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(job, [(r, dose, mode) for r in range(N) for dose in (1, 8) for mode in ('live', 'uncued')]))
    out = {'label': 'EXPLORATORY POWER LOOK, POST HOC; new seeds 52001 + 2r, 52002 + 2r; not the verdict', 'rows': rows, 'power': {}}
    for dose in (1, 8):
        for d in ('forward', 'reverse'):
            lv = [x[d] for x in rows if x['dose'] == dose and x['mode'] == 'live']
            uv = [x[d] for x in rows if x['dose'] == dose and x['mode'] == 'uncued']
            out['power'][f'dose{dose}_{d}'] = power_block(lv, uv)
    with open(os.path.join(HERE, 'dose8_look_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out['power'], indent=1))
