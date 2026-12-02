"""CYBERANIMA-1 run 5 (SPEC_RUN5.md): delayed-feed control, intake check, dose sweep. Reuses run 4's measure and null.
  python3 runb5_engine.py smoke      (a short run, K = 60, two replicates; no output kept)
  python3 runb5_engine.py test       -> run5_b.json (refuses unless the determinism check passes)"""
import hashlib, json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb4_lib import last_focus_matrix, corrected, summarise, hit_rate

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('CYBERANIMA_RUN5_DATA', '/home/user/cyberanima1_run5_data')
CAP = 2.5
DOSES = (0.25, 0.5, 1.0, 2.0, 4.0)
LAG = 20
N = 64


def feed(w, events, dose):
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i * dose)


def run_feed5(sP, sQ, mode, dose=1.0, live=None, K=E.K):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    iP = iQ = 0
    evP, evQ = [[] for _ in range(K)], [[] for _ in range(K)]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        eP = [(e['zone'], e['focus'], e['intake']) for e in P.log[iP:] if e['event'] == 'field_harvest']
        eQ = [(e['zone'], e['focus'], e['intake']) for e in Q.log[iQ:] if e['event'] == 'field_harvest']
        iP, iQ = len(P.log), len(Q.log)
        evP[k - 1], evQ[k - 1] = eP, eQ
        if mode == 'live':
            feed(Q, eP, dose); feed(P, eQ, dose)
        elif mode == 'delayed' and k > LAG:
            feed(Q, live['evP'][k - 1 - LAG], 1.0); feed(P, live['evQ'][k - 1 - LAG], 1.0)
    counts = {'acts_P': len(P.rec_t), 'acts_Q': len(Q.rec_t),
              'harvest_P': sum(len(x) for x in evP), 'harvest_Q': sum(len(x) for x in evQ)}
    return {'evP': evP, 'evQ': evQ}, counts


def arrays(ev):
    k, z, f, i = [], [], [], []
    for kk, lst in enumerate(ev):
        for zz, ff, ii in lst:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii)
    return np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64)


def sha(*arrs):
    h = hashlib.sha256()
    for a in arrs:
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def package(stream, counts, K):
    P = arrays(stream['evP']); Q = arrays(stream['evQ'])
    inv = {'acts_equal_harvest_P': counts['acts_P'] == counts['harvest_P'],
           'acts_equal_harvest_Q': counts['acts_Q'] == counts['harvest_Q'],
           'zones_in_range': bool(P[1].min() >= 0 and P[1].max() <= 9 and Q[1].min() >= 0 and Q[1].max() <= 9),
           'focus_in_range': bool(P[2].min() >= 0 and P[2].max() <= 2 and Q[2].min() >= 0 and Q[2].max() <= 2),
           'intake_nonnegative': bool(P[3].min() >= 0 and Q[3].min() >= 0)}
    return {'P': P, 'Q': Q, 'LP': last_focus_matrix(P[0], P[1], P[2], n_int=K), 'LQ': last_focus_matrix(Q[0], Q[1], Q[2], n_int=K),
            'invariants': inv}


def job(args):
    r, sP, sQ, K = args
    out = {'replicate': r}
    live1, c1 = run_feed5(sP, sQ, 'live', 1.0, K=K)
    out['live_1.0'] = package(live1, c1, K)
    for d in DOSES:
        if d == 1.0:
            continue
        s, c = run_feed5(sP, sQ, 'live', d, K=K)
        out[f'live_{d}'] = package(s, c, K)
    s, c = run_feed5(sP, sQ, 'delayed', 1.0, live=live1, K=K)
    out['delayed_1.0'] = package(s, c, K)
    s, c = run_feed5(sP, sQ, 'uncued', 1.0, K=K)
    out['uncued'] = package(s, c, K)
    return out


def fed_advantage(recQ, LP):
    """Intake of fed-channel harvests minus other harvests, in zones where the partner had a focus in the previous interval."""
    k, z, f, i = recQ
    m = k >= 1
    k, z, f, i = k[m], z[m], f[m], i[m]
    fz = LP[k - 1, z].astype(int)
    el = fz >= 0
    fed = el & (f == fz); other = el & (f != fz)
    if fed.sum() == 0 or other.sum() == 0:
        return float('nan')
    return float(i[fed].mean() - i[other].mean())


def determinism(K=E.K):
    a, _ = run_feed5(59001, 59002, 'live', 1.0, K=K)
    b, _ = run_feed5(59001, 59002, 'live', 1.0, K=K)
    A = arrays(a['evP']) + arrays(a['evQ']); B = arrays(b['evP']) + arrays(b['evQ'])
    same = all(np.array_equal(x, y) for x, y in zip(A, B))
    return bool(same)


def smoke():
    res = [job((r, 59001 + 2 * r, 59002 + 2 * r, 60)) for r in range(2)]
    for x in res:
        print('smoke replicate', x['replicate'], 'keys', sorted(k for k in x if k != 'replicate'))
    print('smoke live_1.0 hit (replicate 0):', round(hit_rate(res[0]['live_1.0']['Q'], res[0]['live_1.0']['LP']), 5),
          'fed advantage:', round(fed_advantage(res[0]['live_1.0']['Q'], res[0]['live_1.0']['LP']), 6))


def test():
    if not determinism():
        raise SystemExit('refused: determinism check failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job, [(r, 59001 + 2 * r, 59002 + 2 * r, E.K) for r in range(N)]))
    conds = ['live_0.25', 'live_0.5', 'live_1.0', 'live_2.0', 'live_4.0', 'delayed_1.0', 'uncued']
    C = {}
    for c in conds:
        LP = [x[c]['LP'] for x in res]
        C[c] = [corrected(res[r][c]['Q'], LP, r)['corrected'] for r in range(N)]
    unc = np.array(C['uncued'])
    eff = {d: np.array(C[f'live_{d}']) - unc for d in ('0.25', '0.5', '1.0', '2.0', '4.0')}
    p1 = np.array(C['live_1.0']) - np.array(C['delayed_1.0'])
    x_log = np.log2(np.array([0.25, 0.5, 1.0, 2.0, 4.0]))
    slopes = np.array([np.polyfit(x_log, np.array([eff[d][r] for d in ('0.25', '0.5', '1.0', '2.0', '4.0')]), 1)[0] for r in range(N)])
    adv = np.array([fed_advantage(res[r]['live_1.0']['Q'], res[r]['live_1.0']['LP']) for r in range(N)])
    adv = adv[np.isfinite(adv)]

    def one_sided(x):
        s = summarise(x); p = 0.5 * math.erfc(s['t'] / math.sqrt(2)); s['one_sided_p_normal'] = float(p)
        return s
    tests = {'P1_delayed_control': one_sided(p1), 'P2_dose_slope': one_sided(slopes), 'P3_fed_channel_intake': one_sided(adv)}
    order = sorted(tests, key=lambda k: tests[k]['one_sided_p_normal'])
    holm = {}
    for rank, name in enumerate(order):
        threshold = 0.05 / (len(order) - rank)
        holm[name] = {'threshold': threshold, 'significant': bool(tests[name]['one_sided_p_normal'] < threshold and tests[name]['mean'] > 0)}
    out = {'what': 'RUN 5 (SPEC_RUN5.md): delayed-feed control, intake check, dose sweep; not registered with the operator',
           'replicates': N, 'seeds': 'P 59001 + 2r, Q 59002 + 2r', 'tests': tests, 'holm': holm,
           'corrected_forward_means': {c: float(np.mean(C[c])) for c in conds},
           'forward_effect_vs_uncued_by_dose': {d: summarise(eff[d]) for d in eff},
           'intake_by_condition': {c: float(np.mean([x[c]['Q'][3].mean() for x in res])) for c in ('live_1.0', 'delayed_1.0', 'uncued')},
           'invariants_all_pass': bool(all(all(v for v in x[c]['invariants'].values()) for x in res for c in conds)),
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run5_b.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in ('holm', 'corrected_forward_means', 'invariants_all_pass')}, indent=1))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'smoke': smoke, 'test': test}.get(cmd, lambda: print(__doc__))()
