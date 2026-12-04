"""CYBERANIMA-1 run 10bc: run 10b (SPEC_RUN10B.md, unchanged) on the canonical zone partition (AMENDMENT_10BC_CANONICAL.md).
Does form follow matter? Run 10's design on fresh seeds, 350 replicates.

The variant is an in-memory patch of one line of legacy_engine.py (gate V1); the source file is read, never written.
The feed is run 10's: the partner's harvest intake (dose 1), deposited into the recipient's stock at the same zone and
channel, capped at 2.5. This module does not import the engine at top level: each worker imports the engine it needs.
The engine reads CG_TOPOLOGY at import; this module refuses unless it is canonical.
  python3 runb10bc_engine.py determinism -> determinism_b10bc.json (V2 and G0)
  python3 runb10bc_engine.py test        -> run10bc_b.json (refuses unless V2 and G0 pass; V1 is checked on every patch)
"""
import hashlib, json, math, multiprocessing as mp, os, random, sys, time, types
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb4_lib import last_focus_matrix, summarise

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.environ.get('CYBERANIMA_ENGINE', os.path.abspath(os.path.join(HERE, '..', '..', 'cybergothic', 'engine_r7')))
# The digit worlds run with weight_mode == "uniform": the walk picks uniformly among the exits (SPEC_RUN10_A1.md).
# The variant weights the same walk by the destination's total stock.
OLD = '([1.0] * len(exits) if self.weight_mode == "uniform" else'
NEW = '([(1 + 0.2 * sum(self.field[to])) for to in exits] if self.weight_mode == "uniform" else'
CAP = 2.5
K = 2000
N = 350
SEED_P0, SEED_Q0 = 70001, 70002          # replicate r: P = SEED_P0 + 2r, Q = SEED_Q0 + 2r
DET_SEEDS = (70001, 70002)               # replicate 0, for V2 and G0
ALPHA = 0.05

# The partition (AMENDMENT_10BC_CANONICAL.md): the engine reads CG_TOPOLOGY at import. This run is on the canonical partition.
sys.path.insert(0, ENGINE_DIR)
import topology as _topology  # noqa: E402
TOPOLOGY = _topology.MODE
if TOPOLOGY != 'canonical':
    raise SystemExit(f'refused (run 10bc): CG_TOPOLOGY must be canonical, not {TOPOLOGY!r}')


# ---- the one-sided Student t tail (exact; regularised incomplete beta, continued fraction) -------------------------------

def _betacf(a, b, x):
    FPMIN, EPS = 1e-300, 3e-16
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, 10000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def _betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t, df):
    """One-sided P(T > t) for Student's t with df degrees of freedom."""
    two = _betainc(df / 2.0, 0.5, df / (df + t * t))      # P(|T| > |t|)
    return 0.5 * two if t >= 0 else 1.0 - 0.5 * two


# ---- the variant (V1) and the runs --------------------------------------------------------------------------------------

def install_variant():
    """V1: patch the movement weight in memory, exactly once. Returns the source hashes."""
    path = os.path.join(ENGINE_DIR, 'legacy_engine.py')
    with open(path) as fh:
        src = fh.read()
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


def bookkeeping(R):
    bk = bool(np.all((R['aP'][1:] - R['aP'][:-1]) == (R['bP'] - R['dP'])[1:]) and
              np.all((R['aQ'][1:] - R['aQ'][:-1]) == (R['bQ'] - R['dQ'])[1:]))
    return bk


def package(R):
    """Full arrays, for the determinism check only (one replicate)."""
    out = {}
    for name in ('P', 'Q'):
        k, z, f, i = arrays(R['ev' + name])
        out[name] = {'k': k, 'z': z, 'f': f, 'i': i, 'L': last_focus_matrix(k, z, f, n_int=K), 'lastZ': last_zone(k, z)}
    out['bookkeeping'] = bookkeeping(R)
    out['acts_equal_harvest'] = bool(R['acts'][0] == len(out['P']['k']) and R['acts'][1] == len(out['Q']['k']))
    return out


def slim(R):
    """What the zone echo and the checks need: P's last harvest zone per interval, Q's action records, and the checks."""
    kP, zP, fP, _ = arrays(R['evP'])
    kQ, zQ, fQ, _ = arrays(R['evQ'])
    ranges_ok = all(bool(np.all((z >= 0) & (z <= 9)) and np.all((f >= 0) & (f <= 2))) for z, f in ((zP, fP), (zQ, fQ)))
    return {'lastZP': last_zone(kP, zP), 'kQ': kQ, 'zQ': zQ, 'bookkeeping': bookkeeping(R),
            'acts_equal_harvest': bool(R['acts'][0] == len(kP) and R['acts'][1] == len(kQ)), 'ranges_ok': ranges_ok}


def job_base(args):
    r, sP, sQ = args
    import runb_engine as E
    return {'replicate': r, 'live': slim(run_feed(E, sP, sQ, 'live')), 'uncued': slim(run_feed(E, sP, sQ, 'uncued'))}


def job_variant(args):
    r, sP, sQ = args
    patch = install_variant()
    import runb_engine as E
    live_raw = run_feed(E, sP, sQ, 'live')
    return {'replicate': r, 'patch': patch, 'live': slim(live_raw),
            'shuffled': slim(run_feed(E, sP, sQ, 'shuffled', live=live_raw, rng=random.Random(7 + r))),
            'uncued': slim(run_feed(E, sP, sQ, 'uncued'))}


def job_det(args):
    patch = install_variant()
    import runb_engine as E
    a = run_feed(E, DET_SEEDS[0], DET_SEEDS[1], 'live')
    b = run_feed(E, DET_SEEDS[0], DET_SEEDS[1], 'live')
    A = package(a); B = package(b)
    same = all(np.array_equal(A[w][x], B[w][x]) for w in ('P', 'Q') for x in ('k', 'z', 'f', 'i'))
    return {'patch': patch, 'pass': bool(same), 'live': A}


def job_base_det(args):
    import runb_engine as E          # no patch in this process: the base engine
    return package(run_feed(E, DET_SEEDS[0], DET_SEEDS[1], 'live'))


def determinism():
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
        v = ex.submit(job_det, (0,)).result()
    with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
        b = ex.submit(job_base_det, (0,)).result()
    # G0: the variant must change the trajectories. The zone sequences of the live replicate-0 run on the same seeds must differ.
    differs = not all(np.array_equal(v['live'][w]['z'], b[w]['z']) for w in ('P', 'Q'))
    out = {'topology': TOPOLOGY, 'seeds': {'P': DET_SEEDS[0], 'Q': DET_SEEDS[1]}, 'patch': v['patch'],
           'V2_variant_repeat_same': v['pass'], 'G0_variant_differs_from_base': bool(differs),
           'pass': bool(v['pass'] and differs),
           'what': ('V2: the variant live run of replicate 0 is repeated; zone and focus arrays must match. G0: the variant live zone '
                    'sequence differs from the base engine on the same seeds (SPEC_RUN10_A1.md).')}
    with open(os.path.join(HERE, 'determinism_b10bc.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def zone_rate(kQ, zQ, lastZp):
    m = kQ >= 1
    kk = kQ[m] - 1; zz = zQ[m]
    lz = lastZp[kk]
    el = lz >= 0
    n = int(el.sum())
    return float(np.sum(el & (lz == zz)) / n) if n else float('nan')


def corrected_zone(res, cond, r):
    """Q's zone hits against P's last harvest zone in the same replicate, corrected by the other replicates' P (the null)."""
    Ls = [res[s][cond]['lastZP'] for s in range(len(res))]
    kQ, zQ = res[r][cond]['kQ'], res[r][cond]['zQ']
    obs = zone_rate(kQ, zQ, Ls[r])
    nulls = [zone_rate(kQ, zQ, Ls[s]) for s in range(len(res)) if s != r]
    return float(obs - np.nanmean(nulls))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b10bc.json')))
    if not det['pass']:
        raise SystemExit('refused (V2, G0): determinism failed')
    t0 = time.time()
    ctx = mp.get_context('spawn')
    args = [(r, SEED_P0 + 2 * r, SEED_Q0 + 2 * r) for r in range(N)]
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        base = list(ex.map(job_base, args))
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        var = list(ex.map(job_variant, args))
    Cb_live = np.array([corrected_zone(base, 'live', r) for r in range(N)])
    Cb_unc = np.array([corrected_zone(base, 'uncued', r) for r in range(N)])
    Cv_live = np.array([corrected_zone(var, 'live', r) for r in range(N)])
    Cv_unc = np.array([corrected_zone(var, 'uncued', r) for r in range(N)])
    Cv_shuf = np.array([corrected_zone(var, 'shuffled', r) for r in range(N)])
    DiD = (Cv_live - Cv_unc) - (Cb_live - Cb_unc)
    V3 = all(x[c]['bookkeeping'] and x[c]['acts_equal_harvest'] and x[c]['ranges_ok'] for x in base for c in ('live', 'uncued')) and \
        all(x[c]['bookkeeping'] and x[c]['acts_equal_harvest'] and x[c]['ranges_ok'] for x in var for c in ('live', 'shuffled', 'uncued'))
    primary = summarise(DiD)
    primary['p_one_sided'] = float(t_sf(primary['t'], primary['n'] - 1))
    primary_pass = bool(V3 and primary['p_one_sided'] < ALPHA and primary['mean'] > 0)
    out = {'topology': TOPOLOGY,
           'what': 'RUN 10bc (AMENDMENT_10BC_CANONICAL.md; SPEC_RUN10B.md unchanged): run 10b on the canonical partition. Does form follow matter? Run 10 design on fresh seeds, 350 replicates; not a rescue of run 10.',
           'replicates': N, 'seeds': {'P': f'{SEED_P0} + 2r', 'Q': f'{SEED_Q0} + 2r', 'r': f'0 to {N - 1}'}, 'K_intervals': K,
           'patch': var[0]['patch'],
           'primary_DiD_zone': primary,
           'base_zone_live_minus_uncued': summarise(Cb_live - Cb_unc),
           'variant_zone_live_minus_uncued': summarise(Cv_live - Cv_unc),
           'variant_zone_live_minus_shuffled': summarise(Cv_live - Cv_shuf),
           'corrected_zone_means': {'base_live': float(Cb_live.mean()), 'base_uncued': float(Cb_unc.mean()),
                                    'variant_live': float(Cv_live.mean()), 'variant_uncued': float(Cv_unc.mean()),
                                    'variant_shuffled': float(Cv_shuf.mean())},
           'V3_bookkeeping_acts_and_ranges_pass': bool(V3), 'void': bool(not V3),
           'primary_pass': primary_pass,
           'decision': ('matter shapes form in the variant (primary passes)' if primary_pass else
                        'form does not follow matter at this coupling in this variant; not established (primary does not pass)'),
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, 'run10bc_b.json'), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('primary_DiD_zone', 'base_zone_live_minus_uncued', 'variant_zone_live_minus_uncued',
                                           'corrected_zone_means', 'V3_bookkeeping_acts_and_ranges_pass', 'primary_pass', 'decision')},
                     indent=1, default=float))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'determinism': determinism, 'test': test}.get(cmd, lambda: print(__doc__))()
