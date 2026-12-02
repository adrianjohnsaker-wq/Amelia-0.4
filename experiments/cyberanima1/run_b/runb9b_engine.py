"""CYBERANIMA-1 run 9b (SPEC_RUN9_A2.md, registered): run 9's test with the reproduction count corrected, the population
ceiling varied (90, 180, 360), longer lags for the haunt test, and a shuffled-timing control.

Each world counts births, population_cap events and every fission the engine refuses at the population cap (an audit
event emitted before the engine's own fission, which is then called unchanged). check_gates() reproduces run 9's
trajectories with the audit event on seeds 67001 and 67002, repeats a live replicate, and checks the ceiling binds.

  python3 runb9b_engine.py determinism   -> determinism_b9b.json (refuses to write a pass unless every gate passes)
  python3 runb9b_engine.py test          -> run9b_b.json (refuses unless determinism_b9b.json passes)
  python3 runb9b_engine.py smoke         -> a short development run (K = 200, one replicate); nothing is written
"""
import json
import math
import os
import platform
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runb_engine as E  # noqa: E402
import runb9_engine as R9  # noqa: E402
from runb4_lib import last_focus_matrix, corrected, summarise  # noqa: E402

DOSES = R9.DOSES                       # (0.25, 0.5, 1.0, 2.0, 4.0)
CEILINGS = (90, 180, 360)              # population ceiling (max_agents) as a varied condition; 180 is the engine default
DEFAULT_C = 180
LAGS = (50, 100, 150, 200)             # haunt lags (SPEC_RUN9_A2.md section 3)
RHO_LAGS = (2, 5, 10, 20, 50, 100, 150, 200)
RHO_THRESHOLD = 0.05
CAP = R9.CAP
N = 64
K = 2000
SEED_P0, SEED_Q0 = 69001, 69002        # fresh seeds: P = 69001 + 2r, Q = 69002 + 2r


class BlockCountWorld(E.ActingWorld):
    """Run 9's world plus one audit event: a fission the engine refuses at the population cap emits 'fission_blocked',
    then defers to the engine's own fission. The engine's condition is repeated exactly (energy at least 4, population at
    the ceiling). Nothing else changes; check_gates() tests this against run 9."""

    def fission(self, agent):
        if agent.energy >= 4.0 and len(self.agents) >= self.cfg.max_agents:
            self.emit('fission_blocked', agent=agent.ident, zone=agent.zone)
        return super().fission(agent)


def make_world(seed, C):
    w = E.create_world(seed, cls=BlockCountWorld)
    w.cfg.max_agents = int(C)
    if w.cfg.max_agents != int(C):
        raise RuntimeError('ceiling not applied')
    return w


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


def run9b(sP, sQ, mode, C=DEFAULT_C, dose=1.0, lag=0, live=None, perm=None, K=K):
    """mode: live (both worlds fed from the partner's harvests of the same interval, at the given dose), delayed (fed from the
    partner's harvests lag intervals earlier, taken from the live dose-1 record), shuffled (fed at interval k from the live
    dose-1 record of interval perm[k], so the same feed in a random order), uncued (no feed)."""
    P = make_world(sP, C)
    Q = make_world(sQ, C)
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
        elif mode == 'shuffled':
            j = perm[k - 1]
            R9.feed(Q, live['evP'][j], 1.0)
            R9.feed(P, live['evQ'][j], 1.0)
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


def summary_of(o, C):
    att = births = blk = cps = 0.0
    living, at_c, surplus, maxa = [], [], [], 0
    for w in ('P', 'Q'):
        b = float(o[w]['births'].sum())
        c = float(o[w]['caps'].sum())
        x = float(o[w]['blocked'].sum())
        births += b
        cps += c
        blk += x
        att += b + c + x
        al = o[w]['alive']
        living.append(float(al.mean()))
        at_c.append(float(np.mean(al >= o[w]['max_agents'])))
        surplus.append(float(np.mean(o[w]['snap'] >= CAP - 1e-6)))
        maxa = max(maxa, int(al.max()))
    return {'C': int(C), 'attempts': att, 'births': births, 'blocked': blk, 'caps': cps,
            'living_mean': float(np.mean(living)), 'share_at_ceiling': float(np.mean(at_c)),
            'surplus_share': float(np.mean(surplus)), 'max_alive': maxa}


def pack(o, C):
    ok = all(o[w]['bookkeeping'] for w in ('P', 'Q')) and all(o['invariants'].values())
    return {'summary': summary_of(o, C), 'Qh': o['Q']['H'], 'PL': o['P']['L'], 'inv': bool(ok)}


def job9b(args):
    r, sP, sQ, Kk = args
    conds = {}
    live1 = None
    for C in CEILINGS:
        for d in DOSES:
            o = run9b(sP, sQ, 'live', C=C, dose=d, K=Kk)
            if C == DEFAULT_C and d == 1.0:
                live1 = o
            conds[f'live_{C}_{d}'] = pack(o, C)
    for L in LAGS:
        conds[f'delayed_{DEFAULT_C}_{L}'] = pack(run9b(sP, sQ, 'delayed', C=DEFAULT_C, lag=L, live=live1, K=Kk), DEFAULT_C)
    perm = list(range(Kk))
    random.Random(sP * 2 + 12345).shuffle(perm)
    conds[f'shuffled_{DEFAULT_C}'] = pack(run9b(sP, sQ, 'shuffled', C=DEFAULT_C, live=live1, perm=perm, K=Kk), DEFAULT_C)
    for C in CEILINGS:
        conds[f'uncued_{C}'] = pack(run9b(sP, sQ, 'uncued', C=C, K=Kk), C)
    rho = {L: [R9.stock_memory(live1[w]['snap'], L) for w in ('P', 'Q')] for L in RHO_LAGS}
    return {'replicate': r, 'cond': conds, 'rho': rho, 'inv': all(c['inv'] for c in conds.values())}


def check_gates(K_full=K):
    out = {}
    # G1: a live replicate, repeated, gives identical harvests, births, blocked and deaths
    a = run9b(SEED_P0, SEED_Q0, 'live', C=DEFAULT_C, dose=1.0, K=K_full)
    b = run9b(SEED_P0, SEED_Q0, 'live', C=DEFAULT_C, dose=1.0, K=K_full)
    out['G1_repeat_same'] = bool(
        all(np.array_equal(a[w]['H'][j], b[w]['H'][j]) for w in ('P', 'Q') for j in range(len(a[w]['H']))) and
        all(np.array_equal(a[w][k], b[w][k]) for w in ('P', 'Q') for k in ('births', 'blocked', 'deaths')))
    # G2: the audit event leaves run 9's trajectories unchanged at the default ceiling (seeds 67001, 67002; doses 1 and 4)
    ni = {}
    for d in (1.0, 4.0):
        x = R9.run9(67001, 67002, 'live', dose=d, K=K_full)
        y = run9b(67001, 67002, 'live', C=DEFAULT_C, dose=d, K=K_full)
        ni[str(d)] = {w: bool(all(np.array_equal(x[w][k], y[w][k]) for k in ('births', 'deaths', 'alive', 'caps'))
                              and all(np.array_equal(x[w]['H'][j], y[w]['H'][j]) for j in range(len(x[w]['H'])))
                              and np.array_equal(x[w]['snap'], y[w]['snap'])) for w in ('P', 'Q')}
    out['G2_noninvasive_vs_run9'] = ni
    out['G2_pass'] = bool(all(ni[d][w] for d in ni for w in ('P', 'Q')))
    # G3: the ceiling binds where it is set: at 90, alive never exceeds 90 and refusals occur (300 intervals, dose 4)
    c = run9b(SEED_P0, SEED_Q0, 'live', C=90, dose=4.0, K=300)
    out['G3_ceiling_check'] = {'max_alive': [int(c[w]['alive'].max()) for w in ('P', 'Q')],
                               'refusals': [float(c[w]['blocked'].sum()) for w in ('P', 'Q')]}
    out['G3_pass'] = bool(all(c[w]['alive'].max() <= 90 for w in ('P', 'Q')) and any(c[w]['blocked'].sum() > 0 for w in ('P', 'Q')))
    out['G4_invariants_pass'] = bool(a['invariants'] and all(a['invariants'].values()) and a['P']['bookkeeping'] and a['Q']['bookkeeping'])
    return out


def determinism(K_full=K):
    g = check_gates(K_full)
    passed = bool(g['G1_repeat_same'] and g['G2_pass'] and g['G3_pass'] and g['G4_invariants_pass'])
    out = {'what': 'Gates for run 9b: G1 a live replicate repeats exactly; G2 the audit event leaves run 9 trajectories unchanged '
                   '(seeds 67001, 67002, doses 1 and 4); G3 the ceiling binds at 90; G4 invariants and bookkeeping.',
           'environment': {'python': platform.python_version(), 'numpy': np.__version__, 'platform': platform.platform()},
           **g, 'pass': passed}
    with open(os.path.join(HERE, 'determinism_b9b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    if not passed:
        raise SystemExit('determinism and gates failed')


def one_sided(v):
    s = summarise(v)
    s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2)))
    return s


def aggregate(res, rho_threshold=RHO_THRESHOLD):
    """A function of the per-replicate results only: corrected focus rates, the tests, the Holm family and the verdicts."""
    n = len(res)
    names = list(res[0]['cond'].keys())
    Cv = {}
    for c in names:
        Ls = [res[r]['cond'][c]['PL'] for r in range(n)]
        Cv[c] = np.array([corrected(res[r]['cond'][c]['Qh'], Ls, r)['corrected'] for r in range(n)])
    invariants_ok = all(x['inv'] for x in res)
    xs = np.log2(np.array([1.0, 2.0, 4.0]))

    def sm(c, field):
        return np.array([res[r]['cond'][c]['summary'][field] for r in range(n)])

    def slope3(vals):
        return np.array([np.polyfit(xs, np.array([vals[1.0][r], vals[2.0][r], vals[4.0][r]]), 1)[0] for r in range(n)])

    P1, focus_slope, eff = {}, {}, {}
    for C in CEILINGS:
        att = {d: sm(f'live_{C}_{d}', 'attempts') for d in DOSES}
        P1[C] = one_sided(slope3(att))
        eff[C] = {d: Cv[f'live_{C}_{d}'] - Cv[f'uncued_{C}'] for d in DOSES}
        focus_slope[C] = one_sided(slope3(eff[C]))
    E0 = Cv[f'live_{DEFAULT_C}_1.0'] - Cv[f'uncued_{DEFAULT_C}']
    E_L = {L: Cv[f'delayed_{DEFAULT_C}_{L}'] - Cv[f'uncued_{DEFAULT_C}'] for L in LAGS}
    E_shuf = Cv[f'shuffled_{DEFAULT_C}'] - Cv[f'uncued_{DEFAULT_C}']
    rho_mean = {L: float(np.nanmean([v for r in range(n) for v in res[r]['rho'][L]])) for L in RHO_LAGS}
    Q2 = [L for L in LAGS if rho_mean[L] < rho_threshold]
    P2 = None
    if Q2:
        resid = np.mean([Cv[f'delayed_{DEFAULT_C}_{L}'] - Cv[f'shuffled_{DEFAULT_C}'] for L in Q2], axis=0)
        P2 = one_sided(resid)
    family = {'P1_90': P1[90]['p'], 'P1_180': P1[180]['p']}
    means = {'P1_90': P1[90]['mean'], 'P1_180': P1[180]['mean']}
    if P2:
        family['P2'] = P2['p']
        means['P2'] = P2['mean']
    order = sorted(family, key=lambda k: family[k])
    holm, stop = {}, False
    for i, k in enumerate(order):
        thr = 0.05 / (len(order) - i)
        sig = (not stop) and family[k] < thr and means[k] > 0
        if not sig:
            stop = True                     # Holm: rejection stops at the first hypothesis not rejected
        holm[k] = {'p': family[k], 'threshold': thr, 'mean_positive': bool(means[k] > 0), 'significant': bool(sig)}
    accursed = ('supported' if holm['P1_90']['significant'] and holm['P1_180']['significant'] else
                'partly supported' if (holm['P1_90']['significant'] or holm['P1_180']['significant']) else 'not supported')
    if P2 is None:
        haunt = 'not applicable (no lag with stock memory below the threshold)'
    else:
        haunt = ('supported (a trace-specific residual above the shuffled control)' if holm['P2']['significant']
                 else 'not supported')
    sd = lambda C, d, field: float(np.mean([res[r]['cond'][f'live_{C}_{d}']['summary'][field] for r in range(n)]))
    return {
        'replicates': n, 'seeds': 'P 69001 + 2r, Q 69002 + 2r',
        'environment': {'python': platform.python_version(), 'numpy': np.__version__, 'platform': platform.platform()},
        'P1_attempts_slope_by_ceiling': {str(C): P1[C] for C in CEILINGS},
        'P1_360_control_reported_not_gating': P1[360],
        'attempts_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'attempts') for d in DOSES} for C in CEILINGS},
        'blocked_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'blocked') for d in DOSES} for C in CEILINGS},
        'births_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'births') for d in DOSES} for C in CEILINGS},
        'focus_effect_by_ceiling_dose': {str(C): {str(d): float(eff[C][d].mean()) for d in DOSES} for C in CEILINGS},
        'focus_slope_over_1_2_4_by_ceiling': {str(C): focus_slope[C] for C in CEILINGS},
        'surplus_at_cap_share_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'surplus_share') for d in DOSES} for C in CEILINGS},
        'living_mean_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'living_mean') for d in DOSES} for C in CEILINGS},
        'share_of_intervals_at_ceiling_by_ceiling_dose': {str(C): {str(d): sd(C, d, 'share_at_ceiling') for d in DOSES} for C in CEILINGS},
        'echo_lag0_live_dose1_minus_uncued': summarise(E0),
        'echo_curve_mean': {str(L): float(E_L[L].mean()) for L in LAGS},
        'echo_curve_sd': {str(L): float(E_L[L].std(ddof=1)) for L in LAGS},
        'shuffled_minus_uncued_mean': float(E_shuf.mean()),
        'shuffled_minus_uncued_sd': float(E_shuf.std(ddof=1)),
        'stock_memory_rho_mean': {str(L): rho_mean[L] for L in RHO_LAGS},
        'rho_threshold': rho_threshold,
        'P2_lags_qualifying': Q2,
        'P2_haunt_residual_delayed_minus_shuffled': P2,
        'holm': holm,
        'verdict_accursed_share': accursed,
        'verdict_haunt': haunt,
        'invariants_all_pass': bool(invariants_ok), 'void': bool(not invariants_ok),
    }


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b9b.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism and gates did not pass')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job9b, [(r, SEED_P0 + 2 * r, SEED_Q0 + 2 * r, K) for r in range(N)]))
    out = aggregate(res)
    out['what'] = ('RUN 9b (SPEC_RUN9_A2.md, registered): run 9 test with reproduction attempts = births + population_cap events + '
                   'fissions refused at the cap; population ceiling 90, 180, 360; haunt lags 50 to 200 with a shuffled-timing control; '
                   'fresh seeds 69001 onward')
    out['determinism_gates_read'] = {k: det[k] for k in ('G1_repeat_same', 'G2_pass', 'G3_pass', 'G4_invariants_pass')}
    out['seconds'] = round(time.time() - t0)
    with open(os.path.join(HERE, 'run9b_b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('P1_attempts_slope_by_ceiling', 'holm', 'verdict_accursed_share', 'verdict_haunt',
                                           'stock_memory_rho_mean', 'P2_lags_qualifying', 'invariants_all_pass')}, indent=1, default=float))


def smoke():
    """Development only: three replicates on a 200-interval horizon, with the haunt threshold relaxed so that the P2 branch
    runs. Nothing is written."""
    res = [job9b((r, SEED_P0 + 2 * r, SEED_Q0 + 2 * r, 200)) for r in range(3)]
    out = aggregate(res, rho_threshold=1.0)
    print(json.dumps({k: out[k] for k in ('P1_attempts_slope_by_ceiling', 'holm', 'verdict_accursed_share', 'verdict_haunt',
                                           'P2_lags_qualifying', 'invariants_all_pass')}, indent=1, default=float))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'determinism':
        determinism()
    elif cmd == 'test':
        test()
    elif cmd == 'smoke':
        smoke()
    else:
        raise SystemExit('usage: runb9b_engine.py determinism | test | smoke')
