"""CYBERANIMA-1 run 6 (SPEC_RUN6.md): population and survival check; focus-rule subgroup check.
  python3 runb6_engine.py smoke        (a short run; no output kept)
  python3 runb6_engine.py determinism  -> determinism_b6.json
  python3 runb6_engine.py gate3        -> gate3_b6.json (isolated calibration of the group nulls, seeds 61001 onward)
  python3 runb6_engine.py test         -> run6_b.json (refuses unless determinism and Gate 3 pass)"""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb4_lib import last_focus_matrix, summarise

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = 2.5
GROUP_A = (6, 7, 9)
N = 64


def feed(w, events):
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i)


def scan(w, i0, r, kk, K):
    h = []
    for e in w.log[i0:]:
        ev = e['event']
        if ev == 'field_harvest':
            h.append((e['zone'], e['focus'], e['intake'], e['digit']))
        elif ev == 'birth':
            r['births'][kk] += 1
        elif ev == 'death':
            c = str(e.get('cause', 'other'))
            if c not in r['deaths']:
                r['deaths'][c] = np.zeros(K)
            r['deaths'][c][kk] += 1
    return h, len(w.log)


def harv_arrays(hl):
    k, z, f, i, d = [], [], [], [], []
    for kk, lst in enumerate(hl):
        for zz, ff, ii, dd in lst:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii); d.append(dd)
    return (np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64), np.array(d, np.int8))


def run6(sP, sQ, mode, K=E.K):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    rec = {'P': {'alive': np.zeros(K), 'births': np.zeros(K), 'deaths': {}},
           'Q': {'alive': np.zeros(K), 'births': np.zeros(K), 'deaths': {}}}
    alive0 = {'P': len(P.agents), 'Q': len(Q.agents)}
    iP = iQ = 0
    hP_all, hQ_all = [], []
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        hP, iP = scan(P, iP, rec['P'], k - 1, K)
        hQ, iQ = scan(Q, iQ, rec['Q'], k - 1, K)
        rec['P']['alive'][k - 1] = len(P.agents)
        rec['Q']['alive'][k - 1] = len(Q.agents)
        if mode == 'live':
            feed(Q, [(z, f, i) for z, f, i, _ in hP])
            feed(P, [(z, f, i) for z, f, i, _ in hQ])
        hP_all.append(hP); hQ_all.append(hQ)
    out = {'counts': {'acts_P': len(P.rec_t), 'acts_Q': len(Q.rec_t),
                      'harvest_P': sum(len(x) for x in hP_all), 'harvest_Q': sum(len(x) for x in hQ_all)}}
    for name, hl in (('P', hP_all), ('Q', hQ_all)):
        r = rec[name]
        H = harv_arrays(hl)
        dtot = sum(r['deaths'].values()) if r['deaths'] else np.zeros(K)
        prev = np.concatenate([[alive0[name]], r['alive'][:-1]])
        out[name] = {'H': H, 'L': last_focus_matrix(H[0], H[1], H[2], n_int=K), 'alive': r['alive'],
                     'births': r['births'], 'deaths': r['deaths'], 'alive0': alive0[name],
                     'bookkeeping': bool(np.all((r['alive'][1:] - r['alive'][:-1]) == (r['births'] - dtot)[1:]))}  # Amendment A1: from interval 2 (interval 1 is the start-up)
    out['invariants'] = {'acts_equal_harvest_P': out['counts']['acts_P'] == out['counts']['harvest_P'],
                         'acts_equal_harvest_Q': out['counts']['acts_Q'] == out['counts']['harvest_Q'],
                         'digits_in_range': bool(out['P']['H'][4].max() <= 9 and out['Q']['H'][4].max() <= 9),
                         'zones_in_range': bool(out['P']['H'][1].max() <= 9 and out['Q']['H'][1].max() <= 9),
                         'focus_in_range': bool(out['P']['H'][2].max() <= 2 and out['Q']['H'][2].max() <= 2),
                         'intake_nonnegative': bool(out['P']['H'][3].min() >= 0 and out['Q']['H'][3].min() >= 0)}
    return out


def job6(args):
    r, sP, sQ, modes, K = args
    res = {'replicate': r}
    for m in modes:
        res[m] = run6(sP, sQ, m, K)
    return res


def hits_mask(H, mask, Lp):
    k, z, f, i, d = H
    m = (k >= 1) & mask
    kk = k[m] - 1; zz = z[m]; ff = f[m]
    fz = Lp[kk, zz].astype(int)
    el = fz >= 0
    return int(np.sum(el & (fz == ff))), int(np.sum(el))


def rate_mask(H, mask, Lp):
    h, n = hits_mask(H, mask, Lp)
    return h / n if n else float('nan')


def corrected_mask(H, mask, Ls, r):
    obs = rate_mask(H, mask, Ls[r])
    nulls = [rate_mask(H, mask, Ls[s]) for s in range(len(Ls)) if s != r]
    return float(obs - np.nanmean(nulls))


def maskA(H):
    return np.isin(H[4], GROUP_A)


def maskB(H):
    return ~np.isin(H[4], GROUP_A)


def maskDigit(H, dg):
    return H[4] == dg


def smoke():
    res = [job6((r, 60001 + 2 * r, 60002 + 2 * r, ('live', 'uncued'), 60)) for r in range(2)]
    for x in res:
        for m in ('live', 'uncued'):
            o = x[m]
            print('replicate', x['replicate'], m, 'bookkeeping P/Q:', o['P']['bookkeeping'], o['Q']['bookkeeping'],
                  'invariants:', all(o['invariants'].values()), 'alive mean:', round(float(o['P']['alive'].mean()), 2),
                  'births P/Q:', int(o['P']['births'].sum()), int(o['Q']['births'].sum()),
                  'deaths P/Q:', {c: int(v.sum()) for c, v in o['P']['deaths'].items()},
                  'group A share:', round(float(maskA(o['P']['H']).mean()), 3))


def determinism(K=E.K):
    a = run6(60001, 60002, 'live', K)
    b = run6(60001, 60002, 'live', K)
    same = all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(5)) and \
        all(np.array_equal(a[w]['alive'], b[w]['alive']) for w in ('P', 'Q'))
    out = {'what': 'Z: live replicate 0 repeated; harvest and living-count arrays must match', 'pass': bool(same)}
    with open(os.path.join(HERE, 'determinism_b6.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def gate3():
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job6, [(r, 61001 + 2 * r, 61002 + 2 * r, ('uncued',), E.K) for r in range(N)]))
    LP = [x['uncued']['P']['L'] for x in res]
    out = {'what': 'GATE 3: isolated calibration of the group nulls (uncued pairs), seeds 61001 + 2r, 61002 + 2r; criteria as Gate 2',
           'groups': {}}
    ok = True
    for name, fn in (('A', maskA), ('B', maskB)):
        C = [corrected_mask(res[r]['uncued']['Q']['H'], fn(res[r]['uncued']['Q']['H']), LP, r) for r in range(N)]
        s = summarise(C)
        passed = abs(s['mean']) < 0.0005 and abs(s['t']) < 2
        out['groups'][name] = {'summary': s, 'pass': bool(passed)}
        ok = ok and passed
    out['gate3_pass'] = bool(ok)
    with open(os.path.join(HERE, 'gate3_b6.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b6.json')))
    g3 = json.load(open(os.path.join(HERE, 'gate3_b6.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    if not g3['gate3_pass']:
        raise SystemExit('refused: Gate 3 failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job6, [(r, 60001 + 2 * r, 60002 + 2 * r, ('live', 'uncued'), E.K) for r in range(N)]))
    LP = {m: [x[m]['P']['L'] for x in res] for m in ('live', 'uncued')}
    def group_effects(fn):
        C = {m: [corrected_mask(res[r][m]['Q']['H'], fn(res[r][m]['Q']['H']), LP[m], r) for r in range(N)] for m in ('live', 'uncued')}
        return np.array(C['live']) - np.array(C['uncued']), np.array(C['live']), np.array(C['uncued'])
    effA, liveA, uncA = group_effects(maskA)
    effB, liveB, uncB = group_effects(maskB)
    eff6, _, _ = group_effects(lambda H: maskDigit(H, 6))
    eff7, _, _ = group_effects(lambda H: maskDigit(H, 7))
    eff9, _, _ = group_effects(lambda H: maskDigit(H, 9))
    M1 = effA - effB
    alive_both = {m: np.array([np.mean((res[r][m]['P']['alive'] + res[r][m]['Q']['alive']) / 2) for r in range(N)]) for m in ('live', 'uncued')}
    share = {m: np.array([np.mean(np.concatenate([maskA(res[r][m]['P']['H']), maskA(res[r][m]['Q']['H'])])) for r in range(N)]) for m in ('live', 'uncued')}
    starve = {m: np.array([sum(float(res[r][m][w]['deaths'].get('starvation', np.zeros(1)).sum()) for w in ('P', 'Q')) for r in range(N)]) for m in ('live', 'uncued')}
    births = {m: np.array([sum(float(res[r][m][w]['births'].sum()) for w in ('P', 'Q')) for r in range(N)]) for m in ('live', 'uncued')}
    def paired(d, two_sided):
        s = summarise(d)
        p1 = 0.5 * math.erfc(s['t'] / math.sqrt(2))
        s['p'] = float(2 * p1) if two_sided else float(p1)
        s['sides'] = 'two-sided' if two_sided else 'one-sided'
        return s
    tests = {'S1_population': paired(alive_both['live'] - alive_both['uncued'], True),
             'S3_composition': paired(share['live'] - share['uncued'], True),
             'M1_mechanism': paired(M1, False)}
    order = sorted(tests, key=lambda k: tests[k]['p'])
    holm = {}
    for rank, name in enumerate(order):
        thr = 0.05 / (len(order) - rank)
        sig = bool(tests[name]['p'] < thr and (tests[name]['mean'] > 0 if name == 'M1_mechanism' else True))
        holm[name] = {'threshold': thr, 'significant': sig}
    bookkeeping_ok = all(res[r][m][w]['bookkeeping'] for r in range(N) for m in ('live', 'uncued') for w in ('P', 'Q'))
    invariants_ok = all(all(res[r][m]['invariants'].values()) for r in range(N) for m in ('live', 'uncued'))
    out = {'what': 'RUN 6 (SPEC_RUN6.md): population and survival check; focus-rule subgroup check; not registered with the operator',
           'replicates': N, 'seeds': 'P 60001 + 2r, Q 60002 + 2r', 'tests': tests, 'holm': holm,
           'population': {'alive_mean_live': float(alive_both['live'].mean()), 'alive_mean_uncued': float(alive_both['uncued'].mean()),
                          'births_live': float(births['live'].mean()), 'births_uncued': float(births['uncued'].mean()),
                          'starvation_deaths_live': float(starve['live'].mean()), 'starvation_deaths_uncued': float(starve['uncued'].mean()),
                          'share_A_live': float(share['live'].mean()), 'share_A_uncued': float(share['uncued'].mean())},
           'mechanism': {'effect_A': summarise(effA), 'effect_B': summarise(effB), 'effect_digit6': summarise(eff6),
                         'effect_digit7': summarise(eff7), 'effect_digit9': summarise(eff9),
                         'live_A': float(np.mean(liveA)), 'uncued_A': float(np.mean(uncA)),
                         'live_B': float(np.mean(liveB)), 'uncued_B': float(np.mean(uncB))},
           'bookkeeping_all_pass': bool(bookkeeping_ok), 'invariants_all_pass': bool(invariants_ok),
           'void': bool(not (bookkeeping_ok and invariants_ok)), 'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run6_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('holm', 'population', 'bookkeeping_all_pass', 'invariants_all_pass')}, indent=1))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'smoke': smoke, 'determinism': determinism, 'gate3': gate3, 'test': test}.get(cmd, lambda: print(__doc__))()
