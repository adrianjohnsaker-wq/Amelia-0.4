"""CYBERANIMA-1 run 7 (SPEC_RUN7.md): density check and digit-9 rule check. Records every forage decision; dynamics unchanged.
  python3 runb7_engine.py smoke       (a short run; no output kept)
  python3 runb7_engine.py determinism -> determinism_b7.json
  python3 runb7_engine.py test        -> run7_b.json (refuses unless determinism passes)"""
import json, math, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb4_lib import last_focus_matrix, corrected, summarise

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = 2.5
LAG = 20
N = 64
STOCK_THRESHOLD = 0.04


class ProbeWorld(E.ActingWorld):
    """The engine's world, recording each forage decision: (digit, focus before, stock read, intent countdown, focus after, zone, silent)."""
    def __init__(self, config, entropy, populate=True):
        self.fc = []
        super().__init__(config, entropy, populate=populate)

    def forage(self, agent):
        mind = self.minds.get(agent.ident)
        if mind is None:
            return super().forage(agent)
        digit = int(agent.genome[agent.ip])
        before = mind['focus']
        stock_before = self.field[agent.zone][before]
        ttl = mind['intent_ttl']
        silent = (agent.ident == self._silent_id)
        r = super().forage(agent)
        self.fc.append((digit, before, stock_before, ttl, mind['focus'], agent.zone, silent))
        return r


def feed(w, events):
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i)


def new_state(K, alive0):
    return {'iL': 0, 'nfc': 0, 'alive': np.zeros(K), 'births': np.zeros(K), 'deaths': {},
            'harv': [[] for _ in range(K)], 'fc': [[] for _ in range(K)], 'alive0': alive0}


def consume(w, st, kk, K):
    new = w.log[st['iL']:]
    st['iL'] = len(w.log)
    h = []
    for e in new:
        ev = e['event']
        if ev == 'field_harvest':
            h.append((e['zone'], e['focus'], e['intake'], e['digit']))
        elif ev == 'birth':
            st['births'][kk] += 1
        elif ev == 'death':
            c = str(e.get('cause', 'other'))
            if c not in st['deaths']:
                st['deaths'][c] = np.zeros(K)
            st['deaths'][c][kk] += 1
    st['harv'][kk] = h
    st['fc'][kk] = list(w.fc[st['nfc']:])
    st['nfc'] = len(w.fc)
    st['alive'][kk] = len(w.agents)


def arrays_of(st, K):
    k, z, f, i, d = [], [], [], [], []
    for kk in range(K):
        for zz, ff, ii, dd in st['harv'][kk]:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii); d.append(dd)
    H = (np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64), np.array(d, np.int8))
    kf, dg, bf, sk, tt, af, zn, sl = [], [], [], [], [], [], [], []
    for kk in range(K):
        for (digit, before, stock, ttl, after, zone, silent) in st['fc'][kk]:
            kf.append(kk); dg.append(digit); bf.append(before); sk.append(stock); tt.append(ttl); af.append(after); zn.append(zone); sl.append(silent)
    FC = (np.array(kf, np.int32), np.array(dg, np.int8), np.array(bf, np.int8), np.array(sk, np.float64),
          np.array(tt, np.int32), np.array(af, np.int8), np.array(zn, np.int8), np.array(sl, bool))
    return H, FC


def run7(sP, sQ, mode, live=None, rng=None, K=E.K):
    P = E.create_world(sP, cls=ProbeWorld)
    Q = E.create_world(sQ, cls=ProbeWorld)
    S = {'P': new_state(K, len(P.agents)), 'Q': new_state(K, len(Q.agents))}
    evP = [[] for _ in range(K)]; evQ = [[] for _ in range(K)]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        consume(P, S['P'], k - 1, K)
        consume(Q, S['Q'], k - 1, K)
        evP[k - 1] = [(z, f, i) for z, f, i, _ in S['P']['harv'][k - 1]]
        evQ[k - 1] = [(z, f, i) for z, f, i, _ in S['Q']['harv'][k - 1]]
        if mode == 'live':
            feed(Q, evP[k - 1]); feed(P, evQ[k - 1])
        elif mode == 'shuffled' and k > 1:
            j = rng.randrange(0, k - 1)
            feed(Q, live['evP'][j]); feed(P, live['evQ'][j])
        elif mode == 'delayed' and k > LAG:
            feed(Q, live['evP'][k - 1 - LAG]); feed(P, live['evQ'][k - 1 - LAG])
    out = {'evP': evP, 'evQ': evQ}
    for name in ('P', 'Q'):
        st = S[name]
        H, FC = arrays_of(st, K)
        dtot = sum(st['deaths'].values()) if st['deaths'] else np.zeros(K)
        prev = np.concatenate([[st['alive0']], st['alive'][:-1]])
        out[name] = {'H': H, 'FC': FC, 'L': last_focus_matrix(H[0], H[1], H[2], n_int=K), 'alive': st['alive'],
                     'births': st['births'], 'deaths': st['deaths'],
                     'bookkeeping': bool(np.all((st['alive'][1:] - st['alive'][:-1]) == (st['births'] - dtot)[1:])),
                     'aligned': bool(len(H[0]) == len(FC[0]) and np.array_equal(H[0], FC[0]) and np.array_equal(H[2], FC[5]))}
    return out


def job7(args):
    r, sP, sQ, K = args
    res = {'replicate': r}
    live = run7(sP, sQ, 'live', K=K)
    res['live'] = live
    rng = random.Random(7 + r)
    res['shuffled'] = run7(sP, sQ, 'shuffled', live=live, rng=rng, K=K)
    res['delayed'] = run7(sP, sQ, 'delayed', live=live, K=K)
    res['uncued'] = run7(sP, sQ, 'uncued', K=K)
    return res


def d9_mask(FC):
    kf, dg, bf, sk, tt, af, zn, sl = FC
    return (dg == 9) & (~sl) & (tt == 0)


def rule_violations(FC):
    kf, dg, bf, sk, tt, af, zn, sl = FC
    m = d9_mask(FC)
    switched = af[m] != bf[m]
    expected = sk[m] < STOCK_THRESHOLD
    return int(np.sum(switched != expected)), int(m.sum())


def hits_by_stick(res_w, FCm, Lp, H):
    kf, dg, bf, sk, tt, af, zn, sl = FCm
    m = d9_mask(FCm)
    k, z, f, i, d = H
    hk = np.zeros(len(k), bool)
    fz = Lp[np.maximum(k - 1, 0), z].astype(int)
    hit = (k >= 1) & (fz >= 0) & (fz == f.astype(int))
    stuck = (af == bf)
    return {'stuck_hit': int(np.sum(hit[m] & stuck[m])), 'stuck_n': int(np.sum(m & stuck)),
            'switched_hit': int(np.sum(hit[m] & (~stuck[m]))), 'switched_n': int(np.sum(m & (~stuck)))}


def determinism(K=E.K):
    a = run7(62001, 62002, 'live', K=K)
    b = run7(62001, 62002, 'live', K=K)
    same = all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(5)) and \
        all(np.array_equal(a[w]['alive'], b[w]['alive']) for w in ('P', 'Q'))
    out = {'what': 'Z: live replicate 0 repeated; harvest and living-count arrays must match', 'pass': bool(same)}
    with open(os.path.join(HERE, 'determinism_b7.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def smoke():
    res = [job7((r, 62001 + 2 * r, 62002 + 2 * r, 60)) for r in range(2)]
    for x in res:
        for m in ('live', 'uncued', 'shuffled', 'delayed'):
            ok = all(x[m][w]['aligned'] and x[m][w]['bookkeeping'] for w in ('P', 'Q'))
            V, n = rule_violations(x[m]['P']['FC'])
            print('replicate', x['replicate'], m, 'aligned+bookkeeping:', ok, 'digit-9 rule decisions:', n, 'violations:', V,
                  'alive mean:', round(float(x[m]['P']['alive'].mean()), 1))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b7.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job7, [(r, 62001 + 2 * r, 62002 + 2 * r, E.K) for r in range(N)]))
    modes = ('live', 'shuffled', 'delayed', 'uncued')
    invariants = {m: all(res[r][m][w]['aligned'] and res[r][m][w]['bookkeeping'] for r in range(N) for w in ('P', 'Q')) for m in modes}
    # corrected forward effect per mode (cross-replicate null within mode)
    C = {}
    for m in modes:
        LP = [res[r][m]['P']['L'] for r in range(N)]
        C[m] = np.array([corrected(res[r][m]['Q']['H'], LP, r)['corrected'] for r in range(N)])
    # population per replicate and mode
    pop = {m: np.array([np.mean((res[r][m]['P']['alive'] + res[r][m]['Q']['alive']) / 2) for r in range(N)]) for m in modes}
    # digit-9 rule check and stick share per replicate and mode
    viol = {m: sum(rule_violations(res[r][m][w]['FC'])[0] for r in range(N) for w in ('P', 'Q')) for m in modes}
    ndec = {m: sum(rule_violations(res[r][m][w]['FC'])[1] for r in range(N) for w in ('P', 'Q')) for m in modes}
    stuck_share = {m: np.array([np.mean(np.concatenate([(res[r][m][w]['FC'][5][d9_mask(res[r][m][w]['FC'])] ==
                                        res[r][m][w]['FC'][2][d9_mask(res[r][m][w]['FC'])]) for w in ('P', 'Q')]))
                               for r in range(N)]) for m in modes}
    # descriptives: stock at decisions and switch rate by stock band
    bands = [0, 0.01, 0.02, 0.03, 0.04, 0.06, 0.1, 2.6]
    band_stats = {}
    for m in modes:
        stocks, sw = [], []
        for r in range(N):
            for w in ('P', 'Q'):
                FC = res[r][m][w]['FC']; mk = d9_mask(FC)
                stocks.append(FC[3][mk]); sw.append(FC[5][mk] != FC[2][mk])
        s = np.concatenate(stocks); q = np.concatenate(sw)
        band_stats[m] = [{'band': [bands[b], bands[b + 1]], 'n': int(np.sum((s >= bands[b]) & (s < bands[b + 1]))),
                          'switch_rate': float(np.mean(q[(s >= bands[b]) & (s < bands[b + 1])])) if np.any((s >= bands[b]) & (s < bands[b + 1])) else None}
                         for b in range(len(bands) - 1)]
        band_stats[m + '_stock_quantiles'] = {str(p): float(np.quantile(s, p / 100)) for p in (5, 25, 50, 75, 95)}
    # hit analysis: digit-9 decisions, stuck vs switched, live and uncued
    hits = {}
    for m in ('live', 'uncued'):
        agg = {'stuck_hit': 0, 'stuck_n': 0, 'switched_hit': 0, 'switched_n': 0}
        for r in range(N):
            for w, other in (('Q', 'P'),):
                LP = res[r][m][other]['L']
                hb = hits_by_stick(res[r][m], res[r][m][w]['FC'], LP, res[r][m][w]['H'])
                for key in agg: agg[key] += hb[key]
        hits[m] = {'stuck_hit_rate': agg['stuck_hit'] / max(agg['stuck_n'], 1), 'stuck_n': agg['stuck_n'],
                   'switched_hit_rate': agg['switched_hit'] / max(agg['switched_n'], 1), 'switched_n': agg['switched_n']}
    # TOST equivalence of populations
    m_live = float(pop['live'].mean()); margin = 0.10 * m_live
    def tost(diff):
        n = len(diff); mu = diff.mean(); se = diff.std(ddof=1) / math.sqrt(n)
        p1 = 0.5 * math.erfc(((mu + margin) / se) / math.sqrt(2))
        p2 = 1 - 0.5 * math.erfc(((mu - margin) / se) / math.sqrt(2))
        return {'mean_difference': float(mu), 'margin': margin, 'p_tost': float(max(p1, p2)), 'equivalent': bool(max(p1, p2) < 0.05)}
    E1 = tost(pop['shuffled'] - pop['live']); E2 = tost(pop['delayed'] - pop['live'])
    def one_sided(x):
        s = summarise(x); s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2))); return s
    F1 = one_sided(C['live'] - C['shuffled'])
    F2 = one_sided(C['live'] - C['delayed'])
    r_pop = np.corrcoef(pop['live'], C['live'])[0, 1]
    z = 0.5 * math.log((1 + r_pop) / (1 - r_pop)); pz = 0.5 * math.erfc(z * math.sqrt(N - 3) / math.sqrt(2))
    P3 = {'r': float(r_pop), 'p': float(pz)}
    R2 = one_sided(stuck_share['live'] - stuck_share['uncued'])
    fam = {'F1': F1['p'], 'F2': F2['p'], 'P3': P3['p'], 'R2': R2['p']}
    order = sorted(fam, key=lambda k: fam[k])
    holm = {k: {'threshold': 0.05 / (len(order) - rank), 'significant': bool(fam[k] < 0.05 / (len(order) - rank))} for rank, k in enumerate(order)}
    out = {'what': 'RUN 7 (SPEC_RUN7.md): density check and digit-9 rule check; not registered with the operator',
           'replicates': N, 'seeds': 'P 62001 + 2r, Q 62002 + 2r',
           'population_mean': {m: float(pop[m].mean()) for m in modes},
           'corrected_forward_mean': {m: float(C[m].mean()) for m in modes},
           'E1_shuffled_vs_live_population': E1, 'E2_delayed_vs_live_population': E2,
           'F1_live_minus_shuffled': F1, 'F2_live_minus_delayed': F2, 'P3_population_vs_live_effect': P3,
           'R1_rule_violations': viol, 'R1_digit9_decisions': ndec,
           'R2_stuck_share_live_minus_uncued': R2, 'stuck_share_mean': {m: float(stuck_share[m].mean()) for m in modes},
           'switch_rate_by_stock_band': band_stats, 'digit9_hits_by_stick': hits,
           'holm': holm, 'invariants_all_pass': bool(all(invariants.values())), 'void': bool(not all(invariants.values())),
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run7_b.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in ('population_mean', 'R1_rule_violations', 'holm', 'invariants_all_pass')}, indent=1))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'smoke': smoke, 'determinism': determinism, 'test': test}.get(cmd, lambda: print(__doc__))()
