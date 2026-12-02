"""CYBERANIMA-1 run 9 (SPEC_RUN9.md): reproduction across the dose sweep (accursed share) and the echo delay curve (haunt).
  python3 runb9_engine.py smoke          (a short run; no output kept)
  python3 runb9_engine.py determinism    -> determinism_b9.json
  python3 runb9_engine.py test           -> run9_b.json (refuses unless determinism passes)"""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb4_lib import last_focus_matrix, corrected, summarise

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = 2.5
DOSES = (0.25, 0.5, 1.0, 2.0, 4.0)
LAGS = (2, 5, 10, 20)
N = 64


def feed(w, events, dose):
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i * dose)


def new_state(K):
    return {'births': np.zeros(K), 'caps': np.zeros(K), 'deaths': np.zeros(K), 'alive': np.zeros(K),
            'snap': np.zeros((K, 10, 3), np.float32), 'harv': [[] for _ in range(K)]}


def scan(w, i0, st, kk):
    for e in w.log[i0:]:
        ev = e['event']
        if ev == 'field_harvest':
            st['harv'][kk].append((e['zone'], e['focus'], e['intake'], e['digit']))
        elif ev == 'birth':
            st['births'][kk] += 1
        elif ev == 'population_cap':
            st['caps'][kk] += 1
        elif ev == 'death':
            st['deaths'][kk] += 1
    return len(w.log)


def arrays(harv_lists):
    k, z, f, i, d = [], [], [], [], []
    for kk, lst in enumerate(harv_lists):
        for zz, ff, ii, dd in lst:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii); d.append(dd)
    return (np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64), np.array(d, np.int8))


def run9(sP, sQ, mode, dose=1.0, lag=0, live=None, K=2000):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    S = {'P': new_state(K), 'Q': new_state(K)}
    alive0 = {'P': len(P.agents), 'Q': len(Q.agents)}
    iP = iQ = 0
    evP = [[] for _ in range(K)]; evQ = [[] for _ in range(K)]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        iP = scan(P, iP, S['P'], k - 1)
        iQ = scan(Q, iQ, S['Q'], k - 1)
        S['P']['alive'][k - 1] = len(P.agents); S['Q']['alive'][k - 1] = len(Q.agents)
        S['P']['snap'][k - 1] = np.array(P.field, dtype=np.float32)
        S['Q']['snap'][k - 1] = np.array(Q.field, dtype=np.float32)
        evP[k - 1] = [(z, f, i) for z, f, i, _ in S['P']['harv'][k - 1]]
        evQ[k - 1] = [(z, f, i) for z, f, i, _ in S['Q']['harv'][k - 1]]
        if mode == 'live':
            feed(Q, evP[k - 1], dose); feed(P, evQ[k - 1], dose)
        elif mode == 'delayed' and k > lag:
            feed(Q, live['evP'][k - 1 - lag], 1.0); feed(P, live['evQ'][k - 1 - lag], 1.0)
    out = {'evP': evP, 'evQ': evQ}
    for name, w in (('P', P), ('Q', Q)):
        st = S[name]
        H = arrays(st['harv'])
        dtot = st['deaths']
        bk = bool(np.all((st['alive'][1:] - st['alive'][:-1]) == (st['births'] - dtot)[1:]))
        out[name] = {'H': H, 'L': last_focus_matrix(H[0], H[1], H[2], n_int=K), 'births': st['births'], 'caps': st['caps'],
                     'deaths': dtot, 'alive': st['alive'], 'snap': st['snap'], 'bookkeeping': bk,
                     'acts': len(w.rec_t), 'harvests': int(len(H[0]))}
    out['invariants'] = {'acts_equal_harvest': out['P']['acts'] == out['P']['harvests'] and out['Q']['acts'] == out['Q']['harvests'],
                         'digits_in_range': bool(out['Q']['H'][4].max() <= 9 and out['P']['H'][4].max() <= 9),
                         'zones_in_range': bool(out['Q']['H'][1].max() <= 9 and out['P']['H'][1].max() <= 9),
                         'focus_in_range': bool(out['Q']['H'][2].max() <= 2 and out['P']['H'][2].max() <= 2)}
    return out


def strip(o):
    return {k: v for k, v in o.items() if k not in ('evP', 'evQ')}


def job9(args):
    r, sP, sQ, K = args
    res = {'replicate': r}
    live1 = None
    for d in DOSES:
        o = run9(sP, sQ, 'live', dose=d, K=K)
        res[f'live_{d}'] = strip(o)
        if d == 1.0:
            live1 = o
    for L in LAGS:
        res[f'delayed_{L}'] = strip(run9(sP, sQ, 'delayed', dose=1.0, lag=L, live=live1, K=K))
    res['uncued'] = strip(run9(sP, sQ, 'uncued', K=K))
    return res


def determinism(K=2000):
    a = run9(67001, 67002, 'live', dose=1.0, K=K)
    b = run9(67001, 67002, 'live', dose=1.0, K=K)
    same = all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(5)) and \
        all(np.array_equal(a[w]['births'], b[w]['births']) for w in ('P', 'Q'))
    out = {'what': 'Z: live dose-1 replicate 0 repeated; harvest and birth arrays must match', 'pass': bool(same)}
    with open(os.path.join(HERE, 'determinism_b9.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def smoke():
    o = job9((0, 67001, 67002, 60))
    print('smoke conditions:', sorted(k for k in o if k != 'replicate'))
    print('smoke live_1.0 Q births/caps:', float(o['live_1.0']['Q']['births'].sum()), float(o['live_1.0']['Q']['caps'].sum()),
          'bookkeeping:', o['live_1.0']['Q']['bookkeeping'], o['live_1.0']['P']['bookkeeping'])


def stock_memory(snap, L):
    X = snap.reshape(snap.shape[0], -1).astype(float)
    vals = []
    for c in range(X.shape[1]):
        x = X[:, c]
        if x[:-L].std() > 0 and x[L:].std() > 0:
            vals.append(np.corrcoef(x[:-L], x[L:])[0, 1])
    return float(np.mean(vals)) if vals else float('nan')


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b9.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job9, [(r, 67001 + 2 * r, 67002 + 2 * r, 2000) for r in range(N)]))
    conds = [f'live_{d}' for d in DOSES] + [f'delayed_{L}' for L in LAGS] + ['uncued']
    C = {}
    for c in conds:
        Ls = [res[r][c]['P']['L'] for r in range(N)]
        C[c] = np.array([corrected(res[r][c]['Q']['H'], Ls, r)['corrected'] for r in range(N)])
    invariants_ok = all(all(res[r][c]['P']['bookkeeping'] and res[r][c]['Q']['bookkeeping'] and all(res[r][c]['invariants'].values())
                            if 'invariants' in res[r][c] else (res[r][c]['P']['bookkeeping'] and res[r][c]['Q']['bookkeeping'])
                            for c in conds) for r in range(N))
    # reproduction attempts per dose (both worlds)
    att = {d: np.array([float((res[r][f'live_{d}']['P']['births'] + res[r][f'live_{d}']['P']['caps']).sum() +
                              (res[r][f'live_{d}']['Q']['births'] + res[r][f'live_{d}']['Q']['caps']).sum()) for r in range(N)])
           for d in DOSES}
    births_d = {d: np.array([float(res[r][f'live_{d}']['P']['births'].sum() + res[r][f'live_{d}']['Q']['births'].sum()) for r in range(N)])
                for d in DOSES}
    x = np.log2(np.array([1.0, 2.0, 4.0]))
    def slope3(dd):
        return np.array([np.polyfit(x, np.array([dd[1.0][r], dd[2.0][r], dd[4.0][r]]), 1)[0] for r in range(N)])
    s_att = slope3(att); s_births = slope3(births_d)
    # focus effect at each dose (live minus uncued), slope over {1,2,4}
    eff = {d: C[f'live_{d}'] - C['uncued'] for d in DOSES}
    s_focus = np.array([np.polyfit(x, np.array([eff[1.0][r], eff[2.0][r], eff[4.0][r]]), 1)[0] for r in range(N)])
    # echo curve and stock memory
    E_curve = {0: C['live_1.0'] - C['uncued']}
    for L in LAGS:
        E_curve[L] = C[f'delayed_{L}'] - C['uncued']
    rho = {}
    for L in (2, 5, 10, 20):
        vals = []
        for r in range(N):
            for w in ('P', 'Q'):
                vals.append(stock_memory(res[r]['live_1.0'][w]['snap'], L))
        rho[L] = float(np.nanmean(vals))
    qual = [L for L in (10, 20) if rho[L] < 0.05]
    p2_applicable = len(qual) > 0
    def one_sided(v):
        s = summarise(v); s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2))); return s
    P1 = one_sided(s_att)
    P2 = one_sided(np.mean([E_curve[L] for L in qual], axis=0)) if p2_applicable else None
    fam = {'P1': P1['p']} | ({'P2': P2['p']} if P2 else {})
    order = sorted(fam, key=lambda k: fam[k])
    holm = {k: {'threshold': 0.05 / (len(order) - i), 'significant': bool(fam[k] < 0.05 / (len(order) - i) and
                                                                           (P1['mean'] > 0 if k == 'P1' else P2['mean'] > 0))}
            for i, k in enumerate(order)}
    surplus = {}
    for d in DOSES:
        fr = []
        for r in range(N):
            for w in ('P', 'Q'):
                sn = res[r][f'live_{d}'][w]['snap']
                fr.append(float(np.mean(sn >= CAP - 1e-6)))
        surplus[str(d)] = float(np.mean(fr))
    out = {'what': 'RUN 9 (SPEC_RUN9.md): reproduction across the dose sweep and the echo delay curve; not registered with the operator',
           'replicates': N, 'seeds': 'P 67001 + 2r, Q 67002 + 2r',
           'P1_slope_reproduction_attempts': P1, 'P1_slope_births': summarise(s_births),
           'P1_mean_attempts_by_dose': {str(d): float(att[d].mean()) for d in DOSES},
           'births_mean_by_dose': {str(d): float(births_d[d].mean()) for d in DOSES},
           'focus_slope_over_1_2_4': summarise(s_focus),
           'focus_effect_by_dose': {str(d): float(eff[d].mean()) for d in DOSES},
           'echo_curve': {str(L): float(E_curve[L].mean()) for L in E_curve},
           'echo_curve_sd': {str(L): float(E_curve[L].std(ddof=1)) for L in E_curve},
           'stock_memory_rho': {str(L): rho[L] for L in rho},
           'P2_lags_qualifying': qual, 'P2_applicable': bool(p2_applicable),
           'P2_echo_residual': P2, 'holm': holm,
           'surplus_at_cap_share_by_dose': surplus,
           'invariants_all_pass': bool(invariants_ok), 'void': bool(not invariants_ok),
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run9_b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('P1_slope_reproduction_attempts', 'P2_echo_residual', 'stock_memory_rho', 'holm', 'invariants_all_pass')}, indent=1, default=float))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'smoke': smoke, 'determinism': determinism, 'test': test}.get(cmd, lambda: print(__doc__))()
