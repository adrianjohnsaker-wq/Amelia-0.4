"""CYBERANIMA-1 run 9b (SPEC_RUN9_A1.md): run 9's test with the reproduction-attempt count corrected, on fresh seeds.

Each world counts, in addition to run 9's births and population_cap events, every fission the engine refuses at the population
cap. That count is an audit event emitted before the engine's own fission, which is then called unchanged. Nothing else
changes; check_noninvasive() reproduces run 9's births, deaths, living counts, snapshots and harvests on seeds 67001 and
67002 at doses 1 and 4, and determinism() repeats a live replicate.
  python3 runb9b_engine.py determinism   -> determinism_b9b.json (refuses to write a pass unless both checks pass)
  python3 runb9b_engine.py test          -> run9b_b.json (refuses unless determinism_b9b.json passes)
"""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runb_engine as E  # noqa: E402
import runb9_engine as R9  # noqa: E402
from runb4_lib import last_focus_matrix, corrected, summarise  # noqa: E402

DOSES, LAGS, CAP = R9.DOSES, R9.LAGS, R9.CAP
N = 64
SEED_P, SEED_Q = 69001, 69002


class BlockCountWorld(E.ActingWorld):
    """Run 9's world plus one audit event: a fission the engine refuses at the population cap emits 'fission_blocked', then
    defers to the engine's own fission. The engine's condition is repeated exactly (energy at least 4, population at the cap)."""

    def fission(self, agent):
        if agent.energy >= 4.0 and len(self.agents) >= self.cfg.max_agents:
            self.emit('fission_blocked', agent=agent.ident, zone=agent.zone)
        return super().fission(agent)


def new_state9b(K):
    st = R9.new_state(K)
    st['blocked'] = np.zeros(K)
    return st


def scan9b(w, i0, st, kk):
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
        elif ev == 'fission_blocked':
            st['blocked'][kk] += 1
    return len(w.log)


def run9b(sP, sQ, mode, dose=1.0, lag=0, live=None, K=2000):
    P = E.create_world(sP, cls=BlockCountWorld)
    Q = E.create_world(sQ, cls=BlockCountWorld)
    S = {'P': new_state9b(K), 'Q': new_state9b(K)}
    iP = iQ = 0
    evP = [[] for _ in range(K)]
    evQ = [[] for _ in range(K)]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        iP = scan9b(P, iP, S['P'], k - 1)
        iQ = scan9b(Q, iQ, S['Q'], k - 1)
        S['P']['alive'][k - 1] = len(P.agents)
        S['Q']['alive'][k - 1] = len(Q.agents)
        S['P']['snap'][k - 1] = np.array(P.field, dtype=np.float32)
        S['Q']['snap'][k - 1] = np.array(Q.field, dtype=np.float32)
        evP[k - 1] = [(z, f, i) for z, f, i, _ in S['P']['harv'][k - 1]]
        evQ[k - 1] = [(z, f, i) for z, f, i, _ in S['Q']['harv'][k - 1]]
        if mode == 'live':
            R9.feed(Q, evP[k - 1], dose)
            R9.feed(P, evQ[k - 1], dose)
        elif mode == 'delayed' and k > lag:
            R9.feed(Q, live['evP'][k - 1 - lag], 1.0)
            R9.feed(P, live['evQ'][k - 1 - lag], 1.0)
    out = {'evP': evP, 'evQ': evQ}
    for name, w in (('P', P), ('Q', Q)):
        st = S[name]
        H = R9.arrays(st['harv'])
        dtot = st['deaths']
        bk = bool(np.all((st['alive'][1:] - st['alive'][:-1]) == (st['births'] - dtot)[1:]))
        out[name] = {'H': H, 'L': last_focus_matrix(H[0], H[1], H[2], n_int=K), 'births': st['births'],
                     'caps': st['caps'], 'blocked': st['blocked'], 'deaths': dtot, 'alive': st['alive'],
                     'snap': st['snap'], 'bookkeeping': bk, 'acts': len(w.rec_t), 'harvests': int(len(H[0])),
                     'max_agents': int(w.cfg.max_agents)}
    out['invariants'] = {
        'acts_equal_harvest': out['P']['acts'] == out['P']['harvests'] and out['Q']['acts'] == out['Q']['harvests'],
        'digits_in_range': bool(out['Q']['H'][4].max() <= 9 and out['P']['H'][4].max() <= 9),
        'zones_in_range': bool(out['Q']['H'][1].max() <= 9 and out['P']['H'][1].max() <= 9),
        'focus_in_range': bool(out['Q']['H'][2].max() <= 2 and out['P']['H'][2].max() <= 2)}
    return out


def job9b(args):
    r, sP, sQ, K = args
    res = {'replicate': r}
    live1 = None
    for d in DOSES:
        o = run9b(sP, sQ, 'live', dose=d, K=K)
        res[f'live_{d}'] = R9.strip(o)
        if d == 1.0:
            live1 = o
    for L in LAGS:
        res[f'delayed_{L}'] = R9.strip(run9b(sP, sQ, 'delayed', dose=1.0, lag=L, live=live1, K=K))
    res['uncued'] = R9.strip(run9b(sP, sQ, 'uncued', K=K))
    return res


def check_noninvasive(K=2000):
    rows = {}
    for d in (1.0, 4.0):
        a = R9.run9(67001, 67002, 'live', dose=d, K=K)
        b = run9b(67001, 67002, 'live', dose=d, K=K)
        same = {}
        for w in ('P', 'Q'):
            same[w] = bool(all(np.array_equal(a[w][k], b[w][k]) for k in ('births', 'deaths', 'alive', 'caps'))
                           and all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for j in range(len(a[w]['H'])))
                           and np.array_equal(a[w]['snap'], b[w]['snap']))
        rows[str(d)] = same
    return rows


def determinism(K=2000):
    a = run9b(SEED_P, SEED_Q, 'live', dose=1.0, K=K)
    b = run9b(SEED_P, SEED_Q, 'live', dose=1.0, K=K)
    repeat_same = all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(len(a[w]['H']))) and \
        all(np.array_equal(a[w][k], b[w][k]) for w in ('P', 'Q') for k in ('births', 'blocked', 'deaths'))
    ni = check_noninvasive(K)
    noninv = all(ni[d][w] for d in ni for w in ('P', 'Q'))
    out = {'what': 'Z: live dose-1 replicate 0 (seeds 69001, 69002) repeated; harvest, birth, death and blocked arrays must match. '
                   'Also: the audit event leaves run 9 trajectories unchanged (seeds 67001, 67002, doses 1 and 4).',
           'repeat_same': bool(repeat_same), 'noninvasive_check': ni, 'pass': bool(repeat_same and noninv)}
    with open(os.path.join(HERE, 'determinism_b9b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b9b.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job9b, [(r, SEED_P + 2 * r, SEED_Q + 2 * r, 2000) for r in range(N)]))
    conds = [f'live_{d}' for d in DOSES] + [f'delayed_{L}' for L in LAGS] + ['uncued']
    C = {}
    for c in conds:
        Ls = [res[r][c]['P']['L'] for r in range(N)]
        C[c] = np.array([corrected(res[r][c]['Q']['H'], Ls, r)['corrected'] for r in range(N)])
    invariants_ok = all(all(res[r][c]['P']['bookkeeping'] and res[r][c]['Q']['bookkeeping'] and all(res[r][c]['invariants'].values())
                            for c in conds if 'invariants' in res[r][c]) and
                        all(res[r][c]['P']['bookkeeping'] and res[r][c]['Q']['bookkeeping'] for c in conds)
                        for r in range(N))
    # reproduction attempts per dose, both worlds: births, plus population_cap events, plus fissions refused at the cap
    att = {d: np.array([float(sum((res[r][f'live_{d}'][w]['births'] + res[r][f'live_{d}'][w]['caps'] +
                                   res[r][f'live_{d}'][w]['blocked']).sum() for w in ('P', 'Q'))) for r in range(N)])
           for d in DOSES}
    blk = {d: np.array([float(sum(res[r][f'live_{d}'][w]['blocked'].sum() for w in ('P', 'Q'))) for r in range(N)])
           for d in DOSES}
    births_d = {d: np.array([float(sum(res[r][f'live_{d}'][w]['births'].sum() for w in ('P', 'Q'))) for r in range(N)])
                for d in DOSES}
    x = np.log2(np.array([1.0, 2.0, 4.0]))

    def slope3(dd):
        return np.array([np.polyfit(x, np.array([dd[1.0][r], dd[2.0][r], dd[4.0][r]]), 1)[0] for r in range(N)])

    s_att, s_births, s_blk = slope3(att), slope3(births_d), slope3(blk)
    eff = {d: C[f'live_{d}'] - C['uncued'] for d in DOSES}
    s_focus = np.array([np.polyfit(x, np.array([eff[1.0][r], eff[2.0][r], eff[4.0][r]]), 1)[0] for r in range(N)])
    E_curve = {0: C['live_1.0'] - C['uncued']}
    for L in LAGS:
        E_curve[L] = C[f'delayed_{L}'] - C['uncued']
    rho = {}
    for L in (2, 5, 10, 20):
        vals = []
        for r in range(N):
            for w in ('P', 'Q'):
                vals.append(R9.stock_memory(res[r]['live_1.0'][w]['snap'], L))
        rho[L] = float(np.nanmean(vals))
    qual = [L for L in (10, 20) if rho[L] < 0.05]
    p2_applicable = len(qual) > 0

    def one_sided(v):
        s = summarise(v)
        s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2)))
        return s

    P1 = one_sided(s_att)
    P2 = one_sided(np.mean([E_curve[L] for L in qual], axis=0)) if p2_applicable else None
    fam = {'P1': P1['p']} | ({'P2': P2['p']} if P2 else {})
    order = sorted(fam, key=lambda k: fam[k])
    holm = {k: {'threshold': 0.05 / (len(order) - i),
                'significant': bool(fam[k] < 0.05 / (len(order) - i) and (P1['mean'] > 0 if k == 'P1' else P2['mean'] > 0))}
            for i, k in enumerate(order)}
    surplus, living, at_cap, caps_total = {}, {}, {}, 0.0
    for d in DOSES:
        fr, al, ac = [], [], []
        for r in range(N):
            for w in ('P', 'Q'):
                sn = res[r][f'live_{d}'][w]['snap']
                fr.append(float(np.mean(sn >= CAP - 1e-6)))
                a = res[r][f'live_{d}'][w]['alive']
                al.append(float(a.mean()))
                ac.append(float(np.mean(a >= res[r][f'live_{d}'][w]['max_agents'])))
                caps_total += float(res[r][f'live_{d}'][w]['caps'].sum())
        surplus[str(d)] = float(np.mean(fr))
        living[str(d)] = float(np.mean(al))
        at_cap[str(d)] = float(np.mean(ac))
    out = {'what': 'RUN 9b (SPEC_RUN9_A1.md): run 9 test with reproduction attempts = births + population_cap events + '
                   'fissions refused at the cap, on fresh seeds 69001 onward; not registered with the operator',
           'replicates': N, 'seeds': 'P 69001 + 2r, Q 69002 + 2r',
           'P1_slope_attempts': P1, 'P1_slope_births': summarise(s_births), 'P1_slope_blocked': summarise(s_blk),
           'attempts_by_dose': {str(d): float(att[d].mean()) for d in DOSES},
           'births_by_dose': {str(d): float(births_d[d].mean()) for d in DOSES},
           'blocked_by_dose': {str(d): float(blk[d].mean()) for d in DOSES},
           'focus_slope_over_1_2_4': summarise(s_focus),
           'focus_effect_by_dose': {str(d): float(eff[d].mean()) for d in DOSES},
           'echo_curve': {str(L): float(E_curve[L].mean()) for L in E_curve},
           'echo_curve_sd': {str(L): float(E_curve[L].std(ddof=1)) for L in E_curve},
           'stock_memory_rho': {str(L): rho[L] for L in rho},
           'P2_lags_qualifying': qual, 'P2_applicable': p2_applicable,
           'P2_echo_residual': P2,
           'holm': holm,
           'surplus_at_cap_share_by_dose': surplus,
           'living_mean_by_dose': living,
           'share_of_intervals_at_max_agents_by_dose': at_cap,
           'population_cap_events_total': caps_total,
           'invariants_all_pass': bool(invariants_ok), 'void': bool(not invariants_ok),
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run9b_b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('P1_slope_attempts', 'attempts_by_dose', 'blocked_by_dose', 'P2_applicable',
                                           'stock_memory_rho', 'holm', 'share_of_intervals_at_max_agents_by_dose',
                                           'population_cap_events_total', 'invariants_all_pass')}, indent=1, default=float))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'determinism':
        determinism()
    elif cmd == 'test':
        test()
    else:
        raise SystemExit('usage: runb9b_engine.py determinism | test')
