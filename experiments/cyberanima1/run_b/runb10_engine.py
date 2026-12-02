"""CYBERANIMA-1 run 10 (SPEC_RUN10.md): does form follow matter? Base engine against a variant in which zone movement depends on the field.
The variant is an in-memory patch of one line of legacy_engine.py; the source file is read, never written.
This module does not import the engine at top level: each worker imports the engine it needs (base or patched), in its own process.
  python3 runb10_engine.py determinism -> determinism_b10.json
  python3 runb10_engine.py test        -> run10_b.json (refuses unless V1, V2 and G0 pass; see SPEC_RUN10_A1.md)"""
import hashlib, json, math, multiprocessing as mp, os, random, sys, time, types
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb4_lib import last_focus_matrix, corrected, summarise

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.environ.get('CYBERANIMA_ENGINE', '/home/user/cyberanima1-wt/experiments/cybergothic/can2/engine_r7')
# The digit worlds run with weight_mode == "uniform" (the walk picks uniformly among exits, blind to zone number and stock).
# The variant weights the same walk by the destination's total stock, so that form follows matter. The line is patched in
# memory, once; the source file is read, never written. (The first run 10 patched the weighted branch, which these worlds never use.)
OLD = '([1.0] * len(exits) if self.weight_mode == "uniform" else'
NEW = '([(1 + 0.2 * sum(self.field[to])) for to in exits] if self.weight_mode == "uniform" else'
CAP = 2.5
K = 2000
N = 64


def install_variant():
    """V1: patch the movement weight in memory, exactly once. Returns the source hashes."""
    path = os.path.join(ENGINE_DIR, 'legacy_engine.py')
    src = open(path).read()
    n = src.count(OLD)
    if n != 1:
        raise SystemExit(f'refused (V1): the movement weight line was found {n} times, not once')
    vsrc = src.replace(OLD, NEW)
    mod = types.ModuleType('legacy_engine')
    mod.__file__ = path
    sys.modules['legacy_engine'] = mod
    if ENGINE_DIR not in sys.path:
        sys.path.insert(0, ENGINE_DIR)
    exec(compile(vsrc, path, 'exec'), mod.__dict__)
    return {'original_sha256': hashlib.sha256(src.encode()).hexdigest(), 'patched_sha256': hashlib.sha256(vsrc.encode()).hexdigest()}


def feed(w, events):
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i)


def run_feed(E, sP, sQ, mode, live=None, rng=None, K=K):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    iP = iQ = 0
    evP = [[] for _ in range(K)]; evQ = [[] for _ in range(K)]
    bP = np.zeros(K); dP = np.zeros(K); bQ = np.zeros(K); dQ = np.zeros(K)
    aP = np.zeros(K); aQ = np.zeros(K)
    for k in range(1, K + 1):
        P.advance(until_time=float(k)); Q.advance(until_time=float(k))
        for e in P.log[iP:]:
            if e['event'] == 'field_harvest': evP[k - 1].append((e['zone'], e['focus'], e['intake']))
            elif e['event'] == 'birth': bP[k - 1] += 1
            elif e['event'] == 'death': dP[k - 1] += 1
        for e in Q.log[iQ:]:
            if e['event'] == 'field_harvest': evQ[k - 1].append((e['zone'], e['focus'], e['intake']))
            elif e['event'] == 'birth': bQ[k - 1] += 1
            elif e['event'] == 'death': dQ[k - 1] += 1
        iP, iQ = len(P.log), len(Q.log)
        aP[k - 1] = len(P.agents); aQ[k - 1] = len(Q.agents)
        if mode == 'live':
            feed(Q, evP[k - 1]); feed(P, evQ[k - 1])
        elif mode == 'shuffled' and k > 1:
            j = rng.randrange(0, k - 1)
            feed(Q, live['evP'][j]); feed(P, live['evQ'][j])
    return {'evP': evP, 'evQ': evQ, 'bP': bP, 'dP': dP, 'bQ': bQ, 'dQ': dQ, 'aP': aP, 'aQ': aQ,
            'acts': (len(P.rec_t), len(Q.rec_t))}


def arrays(ev):
    k, z, f, i = [], [], [], []
    for kk, lst in enumerate(ev):
        for zz, ff, ii in lst:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii)
    return np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64)


def last_zone(k, z, K=K):
    lz = -np.ones(K, dtype=int)
    for kk, zz in zip(k.tolist(), z.tolist()):
        lz[kk] = zz
    return lz


def package(R):
    out = {}
    for name in ('P', 'Q'):
        k, z, f, i = arrays(R['ev' + name])
        out[name] = {'k': k, 'z': z, 'f': f, 'i': i, 'L': last_focus_matrix(k, z, f, n_int=K), 'lastZ': last_zone(k, z)}
    b = R['bP'] + R['bQ']; d = R['dP'] + R['dQ']
    bk = bool(np.all((R['aP'][1:] - R['aP'][:-1]) == (R['bP'] - R['dP'])[1:]) and np.all((R['aQ'][1:] - R['aQ'][:-1]) == (R['bQ'] - R['dQ'])[1:]))
    out['bookkeeping'] = bk
    out['acts_equal_harvest'] = bool(R['acts'][0] == len(out['P']['k']) and R['acts'][1] == len(out['Q']['k']))
    return out


def job_base(args):
    r, sP, sQ = args
    import runb_engine as E
    out = {'replicate': r}
    out['live'] = package(run_feed(E, sP, sQ, 'live'))
    out['uncued'] = package(run_feed(E, sP, sQ, 'uncued'))
    return out


def job_variant(args):
    r, sP, sQ = args
    patch = install_variant()
    import runb_engine as E
    out = {'replicate': r, 'patch': patch}
    live = run_feed(E, sP, sQ, 'live')
    out['live'] = package(live)
    out['shuffled'] = package(run_feed(E, sP, sQ, 'shuffled', live=live, rng=random.Random(7 + r)))
    out['uncued'] = package(run_feed(E, sP, sQ, 'uncued'))
    return out


def job_det(args):
    patch = install_variant()
    import runb_engine as E
    a = run_feed(E, 68001, 68002, 'live')
    b = run_feed(E, 68001, 68002, 'live')
    A = package(a); B = package(b)
    same = all(np.array_equal(A[w][x], B[w][x]) for w in ('P', 'Q') for x in ('k', 'z', 'f', 'i'))
    return {'patch': patch, 'pass': bool(same), 'live': A}


def job_base_det(args):
    import runb_engine as E          # no patch in this process: the base engine
    return package(run_feed(E, 68001, 68002, 'live'))


def determinism():
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
        v = ex.submit(job_det, (0,)).result()
    with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
        b = ex.submit(job_base_det, (0,)).result()
    # G0 (added in amendment A1): the variant must change the trajectories. The zone sequences of the live replicate-0 run
    # on the same seeds must differ from the base engine's.
    differs = not all(np.array_equal(v['live'][w]['z'], b[w]['z']) for w in ('P', 'Q'))
    out = {'patch': v['patch'], 'V2_variant_repeat_same': v['pass'], 'G0_variant_differs_from_base': bool(differs),
           'pass': bool(v['pass'] and differs),
           'what': ('V2: variant live replicate 0 repeated; zone and focus arrays must match. G0: the variant live zone sequence '
                    'differs from the base engine on the same seeds (the first run 10 patch did not, and its result is void).')}
    with open(os.path.join(HERE, 'determinism_b10.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def zone_rate(recQ, lastZp):
    k, z = recQ['k'], recQ['z']
    m = k >= 1
    kk = k[m] - 1; zz = z[m]
    lz = lastZp[kk]
    el = lz >= 0
    n = int(el.sum())
    return float(np.sum(el & (lz == zz)) / n) if n else float('nan')


def corrected_zone(res, cond, engine_part, r):
    Ls = [res[s][cond][engine_part[0]]['lastZ'] for s in range(len(res))]
    obs = zone_rate(res[r][cond][engine_part[1]], Ls[r])
    nulls = [zone_rate(res[r][cond][engine_part[1]], Ls[s]) for s in range(len(res)) if s != r]
    return float(obs - np.nanmean(nulls))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b10.json')))
    if not det['pass']:
        raise SystemExit('refused (V2): determinism failed')
    t0 = time.time()
    ctx = mp.get_context('spawn')
    args = [(r, 68001 + 2 * r, 68002 + 2 * r) for r in range(N)]
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        base = list(ex.map(job_base, args))
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        var = list(ex.map(job_variant, args))
    def cz(res, cond):
        return np.array([corrected_zone(res, cond, ('P', 'Q'), r) for r in range(N)])
    Cb_live = cz(base, 'live'); Cb_unc = cz(base, 'uncued')
    Cv_live = cz(var, 'live'); Cv_unc = cz(var, 'uncued'); Cv_shuf = cz(var, 'shuffled')
    DiD = (Cv_live - Cv_unc) - (Cb_live - Cb_unc)
    V3 = all(x['live'][w] is not None for x in base for w in ('P',)) and \
        all(x[c]['bookkeeping'] and x[c]['acts_equal_harvest'] for x in base for c in ('live', 'uncued')) and \
        all(x[c]['bookkeeping'] and x[c]['acts_equal_harvest'] for x in var for c in ('live', 'shuffled', 'uncued'))
    def one_sided(v):
        s = summarise(v); s['p'] = float(0.5 * math.erfc(s['t'] / math.sqrt(2))); return s
    out = {'what': 'RUN 10 (SPEC_RUN10.md): does form follow matter? base engine against a variant with field-dependent movement; not registered with the operator',
           'replicates': N, 'seeds': 'P 68001 + 2r, Q 68002 + 2r', 'patch': var[0]['patch'],
           'primary_DiD_zone': one_sided(DiD),
           'base_zone_live_minus_uncued': summarise(Cb_live - Cb_unc),
           'variant_zone_live_minus_uncued': summarise(Cv_live - Cv_unc),
           'variant_zone_live_minus_shuffled': summarise(Cv_live - Cv_shuf),
           'corrected_zone_means': {'base_live': float(Cb_live.mean()), 'base_uncued': float(Cb_unc.mean()),
                                    'variant_live': float(Cv_live.mean()), 'variant_uncued': float(Cv_unc.mean()), 'variant_shuffled': float(Cv_shuf.mean())},
           'V3_bookkeeping_and_acts_pass': bool(V3), 'void': bool(not V3), 'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run10_b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('primary_DiD_zone', 'base_zone_live_minus_uncued', 'variant_zone_live_minus_uncued', 'corrected_zone_means', 'V3_bookkeeping_and_acts_pass')}, indent=1, default=float))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'determinism': determinism, 'test': test}.get(cmd, lambda: print(__doc__))()
