"""CYBERANIMA-1 run 8 (SPEC_RUN8.md): corrected stuck-versus-switched analysis for digit 9. Uses run 7's recording and engine.
  python3 runb8_engine.py smoke
  python3 runb8_engine.py determinism -> determinism_b8.json
  python3 runb8_engine.py gate4       -> gate4_b8.json
  python3 runb8_engine.py test        -> run8_b.json (refuses unless determinism and Gate 4 pass)"""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb7_engine as R7
from runb4_lib import summarise

HERE = os.path.dirname(os.path.abspath(__file__))
N = 128
N_GATE = 64
MIN_GROUP = 50


def masks(FC):
    kf, dg, bf, sk, tt, af, zn, sl = FC
    d9 = (dg == 9) & (~sl) & (tt == 0)
    stuck = (af == bf)
    return d9 & stuck, d9 & (~stuck)


def group_rate(H, mask, Lp):
    k, z, f = H[0], H[1], H[2]
    m = mask & (k >= 1)
    kk = k[m] - 1; zz = z[m]; ff = f[m].astype(int)
    fz = Lp[kk, zz].astype(int)
    el = fz >= 0
    n = int(el.sum())
    return (float(np.sum(el & (fz == ff)) / n) if n else float('nan')), n


def corrected_group(H, mask, Ls, r):
    obs, n = group_rate(H, mask, Ls[r])
    nulls = np.array([group_rate(H, mask, Ls[s])[0] for s in range(len(Ls)) if s != r])
    return float(obs - np.nanmean(nulls)), n


def job8(args):
    r, sP, sQ, modes, K = args
    out = {'replicate': r}
    for m in modes:
        res = R7.run7(sP, sQ, m, K=K)
        out[m] = {'P': res['P'], 'Q': res['Q']}
    return out


def group_stats(res, modes, N_rep):
    st = {}
    for m in modes:
        Ls = [res[r][m]['P']['L'] for r in range(N_rep)]
        CS, CW, nS, nW = [], [], [], []
        for r in range(N_rep):
            FC = res[r][m]['Q']['FC']; H = res[r][m]['Q']['H']
            mS, mW = masks(FC)
            c, n = corrected_group(H, mS, Ls, r); CS.append(c); nS.append(n)
            c, n = corrected_group(H, mW, Ls, r); CW.append(c); nW.append(n)
        st[m] = {'CS': np.array(CS), 'CW': np.array(CW), 'nS': np.array(nS), 'nW': np.array(nW)}
    return st


def one_sided(x):
    s = summarise(x)
    s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2)))
    return s


def determinism(K=2000):
    a = R7.run7(63001, 63002, 'live', K=K)
    b = R7.run7(63001, 63002, 'live', K=K)
    same = all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(5)) and \
        all(np.array_equal(a[w]['FC'][j], b[w]['FC'][j]) for w in ('P', 'Q') for j in range(8))
    out = {'what': 'Z: live replicate 0 repeated; harvest and forage arrays must match', 'pass': bool(same)}
    with open(os.path.join(HERE, 'determinism_b8.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def gate4():
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job8, [(r, 64001 + 2 * r, 64002 + 2 * r, ('uncued',), 2000) for r in range(N_GATE)]))
    st = group_stats(res, ('uncued',), N_GATE)['uncued']
    out = {'what': 'GATE 4: isolated calibration of the stuck and switched nulls (uncued pairs), seeds 64001 + 2r, 64002 + 2r',
           'groups': {}}
    ok = True
    for name, key in (('stuck', 'CS'), ('switched', 'CW')):
        s = summarise(st[key])
        passed = abs(s['mean']) < 0.0005 and abs(s['t']) < 2
        out['groups'][name] = {'summary': s, 'pass': bool(passed)}
        ok = ok and passed
    out['gate4_pass'] = bool(ok)
    with open(os.path.join(HERE, 'gate4_b8.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def smoke():
    res = [job8((r, 63001 + 2 * r, 63002 + 2 * r, ('live', 'uncued'), 60)) for r in range(2)]
    st = group_stats(res, ('live', 'uncued'), 2)
    for m in ('live', 'uncued'):
        print(m, 'CS', np.round(st[m]['CS'], 4), 'CW', np.round(st[m]['CW'], 4), 'nS', st[m]['nS'], 'nW', st[m]['nW'])


def arm_job(args):
    r, sP, sQ, K = args
    res = R7.run7(sP, sQ, 'uncued', K=K)
    return {'P': res['P'], 'Q': res['Q']}


def gate4b():
    """Amendment A1: placebo gate on the primary statistic D, from two independent uncued arms per replicate."""
    with ProcessPoolExecutor(max_workers=4) as ex:
        A = list(ex.map(arm_job, [(r, 65001 + 2 * r, 65002 + 2 * r, 2000) for r in range(N)]))
        B = list(ex.map(arm_job, [(r, 66001 + 2 * r, 66002 + 2 * r, 2000) for r in range(N)]))
    stA = group_stats([{'uncued': A[r]} for r in range(N)], ('uncued',), N)['uncued']
    stB = group_stats([{'uncued': B[r]} for r in range(N)], ('uncued',), N)['uncued']
    ok = np.ones(N, bool)
    for st in (stA, stB):
        ok &= (st['nS'] >= MIN_GROUP) & (st['nW'] >= MIN_GROUP)
    Dp = ((stA['CW'] - stA['CS']) - (stB['CW'] - stB['CS']))[ok]
    s = summarise(Dp)
    reject = abs(s['t']) >= 1.96
    out = {'what': 'GATE 4-prime (Amendment A1): placebo calibration of the primary statistic D on two independent uncued arms; seeds 65001 + 2r, 65002 + 2r (arm A) and 66001 + 2r, 66002 + 2r (arm B)',
           'kept': int(ok.sum()), 'placebo_D': s, 'two_sided_rejects_at_0.05': bool(reject), 'gate4b_pass': bool(not reject)}
    with open(os.path.join(HERE, 'gate4b_b8.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b8.json')))
    g4 = json.load(open(os.path.join(HERE, 'gate4b_b8.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    if not g4['gate4b_pass']:
        raise SystemExit('refused: placebo gate 4-prime failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job8, [(r, 63001 + 2 * r, 63002 + 2 * r, ('live', 'uncued'), 2000) for r in range(N)]))
    st = group_stats(res, ('live', 'uncued'), N)
    small = np.zeros(N, bool)
    for m in ('live', 'uncued'):
        small |= (st[m]['nS'] < MIN_GROUP) | (st[m]['nW'] < MIN_GROUP)
    keep = ~small
    D_all = (st['live']['CW'] - st['live']['CS']) - (st['uncued']['CW'] - st['uncued']['CS'])
    D = D_all[keep]
    primary = one_sided(D)
    out = {'what': 'RUN 8 (SPEC_RUN8.md): corrected stuck-versus-switched analysis for digit 9; not registered with the operator',
           'replicates': N, 'excluded_small_groups': int(small.sum()), 'kept': int(keep.sum()),
           'primary_difference_in_differences': primary,
           'share_D_positive': float(np.mean(D > 0)),
           'within_live_switched_minus_stuck': summarise((st['live']['CW'] - st['live']['CS'])[keep]),
           'within_uncued_switched_minus_stuck': summarise((st['uncued']['CW'] - st['uncued']['CS'])[keep]),
           'live_minus_uncued_stuck': summarise((st['live']['CS'] - st['uncued']['CS'])[keep]),
           'live_minus_uncued_switched': summarise((st['live']['CW'] - st['uncued']['CW'])[keep]),
           'corrected_means': {m: {'stuck': float(st[m]['CS'][keep].mean()), 'switched': float(st[m]['CW'][keep].mean())} for m in ('live', 'uncued')},
           'group_sizes_median': {m: {'stuck': float(np.median(st[m]['nS'])), 'switched': float(np.median(st[m]['nW']))} for m in ('live', 'uncued')},
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run8_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('primary_difference_in_differences', 'share_D_positive', 'corrected_means', 'excluded_small_groups')}, indent=1))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'smoke': smoke, 'determinism': determinism, 'gate4': gate4, 'gate4b': gate4b, 'test': test}.get(cmd, lambda: print(__doc__))()
