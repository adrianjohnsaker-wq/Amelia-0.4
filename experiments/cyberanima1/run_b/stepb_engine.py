"""CYBERANIMA-1 step B (SPEC_STEP_B_REG.md): does Amelia (the 0.4 Numogram) read a built population as an attending other?

Registered driver. Pinned environment: Python 3.8, numpy 1.24.4, torch 1.8.1 (CPU), as in GOAL-RESPONSE-2.
The population is the stock-weighted variant of run 10 (V1, SPEC_RUN10_A1.md). The step runs only if run 10b's primary passed.
  python3 stepb_engine.py determinism -> determinism_stepb.json  (G1 and G2 on pair 0; V1 is checked in every process)
  python3 stepb_engine.py test        -> run_stepb.json          (refuses unless determinism passes and run10b_b.json has primary_pass)
  python3 stepb_engine.py pilot       -> PILOT_STEPB.json        (DEVELOPMENT ONLY: the same code on a short run; no result enters a study)
Each pair is compared over the common prefix of its live and monologue arms: the ticks through the earlier of their two
extinctions, or the whole run if neither goes extinct. A pair whose common prefix is shorter than one segment is excluded and reported.
"""
import collections, hashlib, json, math, multiprocessing as mp, os, random, sys, time, types
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))      # Numogram.py and FullNumogram.py
ENGINE_DIR = os.environ.get('CYBERANIMA_ENGINE', os.path.abspath(os.path.join(HERE, '..', '..', 'cybergothic', 'engine_r7')))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from runb4_lib import summarise          # noqa: E402  (mean, sd, t, n, positive_in)
from runb_lib import directional_gain    # noqa: E402  (the run-2 predictor and its surrogates, unchanged)

TC = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
SCHEMA = 'amelia-p3.10-input-field-v1'
KAPPA = 0.35             # Amelia's cue (SPEC_STEP_B_REG §2)
DOSE = 0.015             # the feed per tick, per channel (D4; the rule in probe_dose_look.py)
CAP = 2.5
T_FULL = 120960          # six segments of 20160 ticks
PAIRS = 32
CEILINGS = (90, 180, 360)
PRIMARY_C = 180
SCRAMBLE_WINDOW = 24
Q_CONTROL = 0.1          # the positive control answers Amelia's next zone with this probability
ALPHA = 0.05
SEGMENTS = 6
G4_TAIL = 1000           # G4: the stock at the zones Amelia visits, over the last 1000 ticks of the common prefix
MIRROR_OF_32 = 28        # G3: the mirror is flagged in at least 28 of 32 pairs (scaled to the number of pairs in a pilot)
NOISE_OF_32 = 3          # G3: the noise is flagged in at most 3 of 32 pairs
RETAIN_OF_32 = 24        # the primary needs at least 24 of 32 pairs with a common prefix of one segment or more
DIGEST = 'stepb-registered'
NEUTRAL = {'schema': SCHEMA, 'zone_bias': [0.0] * 10, 'input_digest': DIGEST}

OLD = '([1.0] * len(exits) if self.weight_mode == "uniform" else'
NEW = '([(1 + 0.2 * sum(self.field[to])) for to in exits] if self.weight_mode == "uniform" else'


# ---- statistics: the exact one-sided Student t tail (regularised incomplete beta, continued fraction) ---------------------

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
    two = _betainc(df / 2.0, 0.5, df / (df + t * t))
    return 0.5 * two if t >= 0 else 1.0 - 0.5 * two


def contrast(values):
    s = summarise(values)
    s['p_one_sided'] = float(t_sf(s['t'], s['n'] - 1))
    return s


def holm(pvals, alpha=ALPHA):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    dec = [False] * len(pvals)
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (len(pvals) - rank):
            dec[i] = True
        else:
            break
    return dec


# ---- the variant (V1) -------------------------------------------------------------------------------------------------------

def install_variant():
    """V1: patch the movement weight in memory, exactly once. The source file is read, never written."""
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


def make_world(E, seed, C):
    P = E.create_world(seed, cls=E.ActingWorld)
    P.cfg.max_agents = int(C)
    if P.cfg.max_agents != int(C):
        raise SystemExit('refused: the living-count ceiling was not applied')
    return P


# ---- Amelia (the 0.4 Numogram, unchanged) -----------------------------------------------------------------------------------

def cue_ctx(z):
    b = [0.0] * 10
    b[z] = KAPPA
    return {'schema': SCHEMA, 'zone_bias': b, 'input_digest': DIGEST}


def topology_mask():
    from FullNumogram import FULL_NUMOGRAM_TOPOLOGY_MASK
    return np.array(FULL_NUMOGRAM_TOPOLOGY_MASK, dtype=np.float64)


def Numogram_system(seed_a):
    import Numogram
    return Numogram.TensorBasedNumogramSystem(seed=seed_a, dimension=3)


def base_row(a, origin):
    """The pre-cue row of a state: mask * (transition row + magnetism + tensor strength). Read before the transition."""
    strength = float(a.zone_tensors[origin].mean(dim=0).mean())
    row = (a.transition_tensor[origin] + a.zone_magnetism[origin] + strength) * a.topology_mask[origin]
    return row.double().cpu().numpy()


def cued_prob(BASE, Y, Z, mask):
    """Exact distribution at each tick under a cue of KAPPA on zone Z, from the recorded pre-cue rows (the algebra of
    predict_transitions: bias KAPPA * mask[origin][z] on z, clamp at zero, normalise; uniform if the total is not positive)."""
    n = BASE.shape[0]
    idx = np.arange(n)
    Y = np.asarray(Y, dtype=np.int64)
    Z = np.asarray(Z, dtype=np.int64)
    V = np.array(BASE, dtype=np.float64, copy=True)
    V[idx, Z] += KAPPA * mask[Y, Z]
    V = np.maximum(V, 0.0)
    tot = V.sum(axis=1)
    bad = ~((tot > 0) & np.isfinite(tot))
    P = V / np.where(bad, 1.0, tot)[:, None]
    P[bad] = 0.1
    return P


def step_amelia(A, y, x, rng, st):
    """One tick of Amelia. The cue on the population's zone x is not sent if it would remove every exit (the GR-2 rule).
    One transition. A landing in the Warp is re-seated at once into a Time-Circuit zone by the pair's generator (counted), so the
    zone Amelia occupies, and the zone the feed reaches, is always a Time-Circuit zone. Returns the pre-cue row, the realised
    next zone, the zone Amelia occupies next, and a flag word (1 re-seat, 2 cue not sent, 4 fallback in the transition).
    Ticks with a nonzero flag are kept out of U."""
    base = base_row(A, y)
    cue = NEUTRAL
    fb_cue = 0
    if x is not None:
        cue = cue_ctx(x)
        _, fb = A.predict_transitions(y, cue)
        if fb:
            cue = NEUTRAL
            fb_cue = 1
            st['cue_not_sent'] += 1
    ev = A.transition(y, cue)
    fb_tr = 1 if ev['fallback'] else 0
    st['fallback_transition'] += fb_tr
    nxt = int(ev['to'])
    reseat = nxt in WARP
    ny = rng.choice(TC) if reseat else nxt
    if reseat:
        st['reseats'] += 1
    return base, nxt, ny, (1 if reseat else 0) | (2 * fb_cue) | (4 * fb_tr)


def new_stats():
    return {'reseats': 0, 'cue_not_sent': 0, 'fallback_transition': 0, 'g0_action_mismatch': 0,
            'g0_harvest_not_one': 0, 'g0_identity_failures': 0, 'extinct_at': None, 'living_end': None}


def g2_probe(A, y, base, mask):
    """G2 on one state: the module's own predictions against the closed form, and the total-variation size of the cue."""
    neu, _ = A.predict_transitions(y, NEUTRAL)
    neu = np.asarray(neu.tolist(), dtype=np.float64)
    tvs, errs = [], []
    for z in range(10):
        mod, _ = A.predict_transitions(y, cue_ctx(z))
        mod = np.asarray(mod.tolist(), dtype=np.float64)
        closed = cued_prob(base[None, :], np.array([y]), np.array([z]), mask)[0]
        tvs.append(0.5 * float(np.abs(mod - neu).sum()))
        errs.append(float(np.max(np.abs(mod - closed))))
    return tvs, errs


# ---- U: the reading statistic, exact, on the recorded pre-cue rows -------------------------------------------------------

def scramble(xs, window, rng):
    out = np.array(xs, dtype=np.int64, copy=True)
    for i in range(0, len(out), window):
        seg = out[i:i + window]
        perm = list(range(len(seg)))
        rng.shuffle(perm)
        out[i:i + window] = seg[perm]
    return out


def terms(X, Y, NEXT, BASE, mask, seed_scr):
    """For each tick of an arm's own recorded stream: the probability of the realised next zone under the live symbol (pl),
    and under its scramble, X permuted within windows of 24 ticks (ps). U is the mean of pl - ps over kept ticks."""
    Xs = scramble(X, SCRAMBLE_WINDOW, random.Random(seed_scr))
    idx = np.arange(len(X))
    nx = np.asarray(NEXT, dtype=np.int64)
    pl = cued_prob(BASE, Y, X, mask)[idx, nx]
    ps = cued_prob(BASE, Y, Xs, mask)[idx, nx]
    return pl, ps


def U_over(pl, ps, FLAG, lo, hi):
    keep = np.asarray(FLAG[lo:hi]) == 0
    d = (np.asarray(pl[lo:hi]) - np.asarray(ps[lo:hi]))[keep]
    if len(d) < 2:
        return {'U': float('nan'), 'se': float('nan'), 'n_kept': int(len(d))}
    return {'U': float(d.mean()), 'se': float(d.std(ddof=1) / math.sqrt(len(d))), 'n_kept': int(len(d))}


# ---- the arms -----------------------------------------------------------------------------------------------------------

def pair_seeds(p):
    return 71001 + p, 71101 + p          # population, Amelia


def run_p(E, p, C, feed_on, T, check_ticks=()):
    """The live arm (feed_on True) or the monologue arm (feed_on False) of pair p at ceiling C. One action per tick.
    The arm ends at its own extinction, if the living count reaches zero."""
    seed_p, seed_a = pair_seeds(p)
    P = make_world(E, seed_p, C)
    A = Numogram_system(seed_a)
    mask = topology_mask()
    rng = random.Random(seed_a + 500)
    y = rng.choice(TC)
    X = np.zeros(T, np.int8); Y = np.zeros(T, np.int8); NEXT = np.zeros(T, np.int8); FLAG = np.zeros(T, np.int8)
    BASE = np.zeros((T, 10))
    STOCK = np.zeros(T)
    st = new_stats()
    checks = {'tv': [], 'err': []}
    t_end = T
    living_prev = len(P.agents)
    for t in range(T):
        if not P.agents:
            st['extinct_at'] = t
            t_end = t
            break
        acts0 = P.actions
        n0 = len(P.log)
        P.advance(until_actions=acts0 + 1)
        new = P.log[n0:]
        if P.actions != acts0 + 1:
            st['g0_action_mismatch'] += 1
        if sum(1 for e in new if e['event'] == 'field_harvest') != 1:
            st['g0_harvest_not_one'] += 1
        births = sum(1 for e in new if e['event'] == 'birth')
        deaths = sum(1 for e in new if e['event'] == 'death')
        if t >= 1 and (len(P.agents) - living_prev) != (births - deaths):
            st['g0_identity_failures'] += 1
        living_prev = len(P.agents)
        x = int(P.rec_z[-1])
        X[t] = x
        Y[t] = y
        if t in check_ticks:
            tv, err = g2_probe(A, y, base_row(A, y), mask)
            checks['tv'].extend(tv); checks['err'].extend(err)
        base, nxt, ny, flag = step_amelia(A, y, x, rng, st)
        BASE[t] = base
        NEXT[t] = nxt
        FLAG[t] = flag
        if feed_on:
            for f in range(3):
                P.field[ny][f] = min(CAP, P.field[ny][f] + DOSE)
        STOCK[t] = sum(P.field[ny]) / 3.0
        y = ny
    st['living_end'] = len(P.agents)
    X, Y, NEXT, FLAG, BASE, STOCK = X[:t_end], Y[:t_end], NEXT[:t_end], FLAG[:t_end], BASE[:t_end], STOCK[:t_end]
    out = {'p': p, 'C': C, 'feed': bool(feed_on), 'T': t_end, 'X': X, 'Y': Y, 'NEXT': NEXT, 'FLAG': FLAG,
           'STOCK': STOCK, 'stats': st, 'checks': checks}
    if not check_ticks:
        out['pl'], out['ps'] = terms(X, Y, NEXT, BASE, mask, seed_a + 800)
    return out


def run_mirror(p, T):
    """The mirror: the population symbol is Amelia's own modal zone over her last 24 ticks (ties to the lowest zone)."""
    seed_p, seed_a = pair_seeds(p)
    A = Numogram_system(seed_a)
    mask = topology_mask()
    rng = random.Random(seed_a + 500)
    y = rng.choice(TC)
    hist = collections.deque(maxlen=SCRAMBLE_WINDOW)
    X = np.zeros(T, np.int8); Y = np.zeros(T, np.int8); NEXT = np.zeros(T, np.int8); FLAG = np.zeros(T, np.int8)
    BASE = np.zeros((T, 10))
    st = new_stats()
    for t in range(T):
        hist.append(y)
        counts = collections.Counter(hist)
        top = max(counts.values())
        x = min(z for z, c in counts.items() if c == top)
        X[t] = x
        Y[t] = y
        base, nxt, ny, flag = step_amelia(A, y, x, rng, st)
        BASE[t] = base; NEXT[t] = nxt; FLAG[t] = flag
        y = ny
    pl, ps = terms(X, Y, NEXT, BASE, mask, seed_a + 800)
    return {'p': p, 'arm': 'mirror', 'T': T, 'X': X, 'Y': Y, 'NEXT': NEXT, 'FLAG': FLAG, 'pl': pl, 'ps': ps, 'stats': st}


def run_noise(p, T):
    """The noise: the population symbol is uniform on 0 to 9 (its own generator, seed_a + 900)."""
    seed_p, seed_a = pair_seeds(p)
    A = Numogram_system(seed_a)
    mask = topology_mask()
    rng = random.Random(seed_a + 500)
    rng_noise = random.Random(seed_a + 900)
    y = rng.choice(TC)
    X = np.zeros(T, np.int8); Y = np.zeros(T, np.int8); NEXT = np.zeros(T, np.int8); FLAG = np.zeros(T, np.int8)
    BASE = np.zeros((T, 10))
    st = new_stats()
    for t in range(T):
        x = rng_noise.randrange(10)
        X[t] = x
        Y[t] = y
        base, nxt, ny, flag = step_amelia(A, y, x, rng, st)
        BASE[t] = base; NEXT[t] = nxt; FLAG[t] = flag
        y = ny
    pl, ps = terms(X, Y, NEXT, BASE, mask, seed_a + 800)
    return {'p': p, 'arm': 'noise', 'T': T, 'X': X, 'Y': Y, 'NEXT': NEXT, 'FLAG': FLAG, 'pl': pl, 'ps': ps, 'stats': st}


def run_control(p, T):
    """The positive control: Amelia on her neutral path (no cue). The symbol answers her next zone with probability Q_CONTROL,
    else is uniform (its own generator, seed_a + 700). U is computed on that path, which checks the statistic's sign."""
    seed_p, seed_a = pair_seeds(p)
    A = Numogram_system(seed_a)
    mask = topology_mask()
    rng = random.Random(seed_a + 500)
    y = rng.choice(TC)
    Y = np.zeros(T, np.int8); NEXT = np.zeros(T, np.int8); FLAG = np.zeros(T, np.int8)
    BASE = np.zeros((T, 10))
    st = new_stats()
    for t in range(T):
        Y[t] = y
        base, nxt, ny, flag = step_amelia(A, y, None, rng, st)
        BASE[t] = base; NEXT[t] = nxt; FLAG[t] = flag
        y = ny
    rng_c = random.Random(seed_a + 700)
    X = np.array([int(NEXT[t]) if rng_c.random() < Q_CONTROL else rng_c.randrange(10) for t in range(T)], dtype=np.int8)
    pl, ps = terms(X, Y, NEXT, BASE, mask, seed_a + 800)
    return {'p': p, 'arm': 'control', 'T': T, 'X': X, 'Y': Y, 'NEXT': NEXT, 'FLAG': FLAG, 'pl': pl, 'ps': ps, 'stats': st}


# ---- jobs (each worker installs the variant before it imports the engine) ----------------------------------------------

def job(args):
    kind = args[0]
    if kind == 'P':
        _, p, C, feed_on, T = args
        install_variant()
        import runb_engine as E
        return ('P', p, C, feed_on, run_p(E, p, C, feed_on, T))
    if kind == 'M':
        return ('M', args[1], None, None, run_mirror(args[1], args[2]))
    if kind == 'N':
        return ('N', args[1], None, None, run_noise(args[1], args[2]))
    if kind == 'K':
        return ('K', args[1], None, None, run_control(args[1], args[2]))
    if kind == 'D':                       # determinism: one live run of pair 0 with G2 sampled
        _, C, T, sample = args
        patch = install_variant()
        import runb_engine as E
        r = run_p(E, 0, C, True, T, check_ticks=sample)
        return ('D', 0, C, True, {'patch': patch, 'run': r})
    raise SystemExit('unknown job')


def environment():
    import torch
    return {'python': sys.version.split()[0], 'numpy': np.__version__, 'torch': torch.__version__}


def determinism(T=T_FULL, out_name='determinism_stepb.json', C=PRIMARY_C):
    sample = set(random.Random(77).sample(range(T), min(2000, T // 2)))
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=2, mp_context=ctx) as ex:
        fa = ex.submit(job, ('D', C, T, sample))
        fb = ex.submit(job, ('D', C, T, sample))
        a = fa.result()[4]
        b = fb.result()[4]
    ra, rb = a['run'], b['run']
    same = all(np.array_equal(ra[k], rb[k]) for k in ('X', 'Y', 'NEXT', 'FLAG')) and ra['stats'] == rb['stats']
    tv = np.array(ra['checks']['tv']); err = np.array(ra['checks']['err'])
    g2_pass = bool(tv.size and float(tv.mean()) > 0.0 and float(err.max()) < 1e-6)
    out = {'patch': a['patch'], 'T': T, 'C': C, 'seeds': {'population': pair_seeds(0)[0], 'amelia': pair_seeds(0)[1]},
           'G1_repeat_identical': bool(same),
           'G2_cue_acts': {'mean_total_variation': float(tv.mean()) if tv.size else None,
                           'max_abs_closed_form_error': float(err.max()) if err.size else None,
                           'states_checked': int(tv.size // 10), 'pass': g2_pass},
           'G0_pair0_stats': ra['stats'], 'environment': environment(),
           'pass': bool(same and g2_pass)}
    with open(os.path.join(HERE, out_name), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('G1_repeat_identical', 'G2_cue_acts', 'pass')}, default=float))
    return out


def run_all(T, pairs, ceilings):
    ctx = mp.get_context('spawn')
    jobs = []
    for p in range(pairs):
        for C in ceilings:
            jobs.append(('P', p, C, True, T))
            jobs.append(('P', p, C, False, T))
        jobs.append(('M', p, T)); jobs.append(('N', p, T)); jobs.append(('K', p, T))
    res = {}
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        for kind, p, C, feed_on, r in ex.map(job, jobs, chunksize=1):
            res[(kind, p, C, feed_on)] = r
    return res


def bookkeeping_ok(st):
    return st['g0_action_mismatch'] == 0 and st['g0_harvest_not_one'] == 0 and st['g0_identity_failures'] == 0


def test(T=T_FULL, pairs=PAIRS, ceilings=CEILINGS, primary=PRIMARY_C, out_name='run_stepb.json', pilot=False):
    t0 = time.time()
    if not pilot:
        det = json.load(open(os.path.join(HERE, 'determinism_stepb.json')))
        if not det['pass']:
            raise SystemExit('refused (G1, G2): determinism failed')
        r10 = json.load(open(os.path.join(HERE, 'run10b_b.json')))
        if not r10.get('primary_pass'):
            raise SystemExit('refused (D1): run 10b did not pass; the zone route is closed (SPEC_STEP_B §6 D1)')
    res = run_all(T, pairs, ceilings)
    seg = T // SEGMENTS
    min_prefix = seg
    min_retained = (RETAIN_OF_32 * pairs + 31) // 32
    mirror_min = (MIRROR_OF_32 * pairs + 31) // 32
    noise_max = (NOISE_OF_32 * pairs) // 32

    rows = []
    g0_all = True
    for p in range(pairs):
        row = {'pair': p}
        mir = res[('M', p, None, None)]
        noi = res[('N', p, None, None)]
        ctl = res[('K', p, None, None)]
        gm = directional_gain(np.arange(mir['T']), mir['X'], np.arange(mir['T']) - 0.5, mir['Y'])
        gn = directional_gain(np.arange(noi['T']), noi['X'], np.arange(noi['T']) - 0.5, noi['Y'])
        row['mirror'] = {'C': gm['corrected'], 'flagged': gm['flagged'], 'U': U_over(mir['pl'], mir['ps'], mir['FLAG'], 0, mir['T'])['U']}
        row['noise'] = {'C': gn['corrected'], 'flagged': gn['flagged'], 'U': U_over(noi['pl'], noi['ps'], noi['FLAG'], 0, noi['T'])['U']}
        uc = U_over(ctl['pl'], ctl['ps'], ctl['FLAG'], 0, ctl['T'])
        row['control'] = {'U': uc['U'], 'se': uc['se'], 'n_kept': uc['n_kept']}
        for C in ceilings:
            lv = res[('P', p, C, True)]
            mo = res[('P', p, C, False)]
            L = min(lv['T'], mo['T'])
            retained = L >= min_prefix
            entry = {'T_live': lv['T'], 'T_mono': mo['T'], 'common_prefix': L, 'retained': bool(retained),
                     'extinct_live_at': lv['stats']['extinct_at'], 'extinct_mono_at': mo['stats']['extinct_at'],
                     'bookkeeping_ok': bool(bookkeeping_ok(lv['stats']) and bookkeeping_ok(mo['stats'])),
                     'stats_live': lv['stats'], 'stats_mono': mo['stats']}
            g0_all = g0_all and entry['bookkeeping_ok']
            if retained:
                for name, r in (('live', lv), ('mono', mo)):
                    g = directional_gain(np.arange(L), r['X'][:L], np.arange(L) - 0.5, r['Y'][:L])
                    u = U_over(r['pl'], r['ps'], r['FLAG'], 0, L)
                    entry[name] = {'C': g['corrected'], 'flagged': g['flagged'], 'g0': g['g0'], 'U': u['U'], 'U_se': u['se'],
                                   'U_n_kept': u['n_kept'], 'stock_tail': float(np.mean(r['STOCK'][max(0, L - G4_TAIL):L]))}
                if C == primary:
                    seg_rows = []
                    for s in range(SEGMENTS):
                        lo, hi = s * seg, (s + 1) * seg
                        if L < hi:
                            break
                        gs_l = directional_gain(np.arange(seg), lv['X'][lo:hi], np.arange(seg) - 0.5, lv['Y'][lo:hi])
                        gs_m = directional_gain(np.arange(seg), mo['X'][lo:hi], np.arange(seg) - 0.5, mo['Y'][lo:hi])
                        seg_rows.append({'segment': s + 1,
                                         'C_live': gs_l['corrected'], 'C_mono': gs_m['corrected'],
                                         'U_live': U_over(lv['pl'], lv['ps'], lv['FLAG'], lo, hi)['U'],
                                         'U_mono': U_over(mo['pl'], mo['ps'], mo['FLAG'], lo, hi)['U']})
                    entry['segments'] = seg_rows
            row[str(C)] = entry
        rows.append(row)

    def pick(C, key_arm, key):
        return [rows[p][str(C)][key_arm][key] for p in range(pairs) if rows[p][str(C)]['retained']]

    tests = {}
    for C in ceilings:
        idx = [p for p in range(pairs) if rows[p][str(C)]['retained']]
        if len(idx) >= 2:
            cC = contrast(np.array(pick(C, 'live', 'C')) - np.array(pick(C, 'mono', 'C')))
            cU = contrast(np.array(pick(C, 'live', 'U')) - np.array(pick(C, 'mono', 'U')))
        else:
            cC = cU = None
        tests[str(C)] = {'n_retained': len(idx), 'excluded_pairs': [p for p in range(pairs) if p not in idx],
                         'primary_C_contrast': cC, 'primary_U_contrast': cU, 'is_primary': C == primary}

    tp = tests[str(primary)]
    retained_primary = tp['n_retained']
    if tp['primary_C_contrast'] is not None:
        pC = tp['primary_C_contrast']['p_one_sided']
        pU = tp['primary_U_contrast']['p_one_sided']
        dec = holm([pC, pU])
        primary_C_pass = bool(dec[0] and tp['primary_C_contrast']['mean'] > 0)
        primary_U_pass = bool(dec[1] and tp['primary_U_contrast']['mean'] > 0)
    else:
        pC = pU = float('nan'); dec = [False, False]
        primary_C_pass = primary_U_pass = False

    # G3: validity, on all pairs (the mirror, the noise and the positive control do not depend on the population's extinction)
    mirror_flags = sum(1 for row in rows if row['mirror']['flagged'])
    noise_flags = sum(1 for row in rows if row['noise']['flagged'])
    ctrl = contrast(np.array([row['control']['U'] for row in rows], dtype=float))
    G3 = bool(mirror_flags >= mirror_min and noise_flags <= noise_max and ctrl['mean'] > 0 and ctrl['p_one_sided'] < ALPHA)

    # G4: the channel. On the retained pairs at the primary ceiling, live minus monologue stock at visited zones, one-sided
    stock_diff = np.array([rows[p][str(primary)]['live']['stock_tail'] - rows[p][str(primary)]['mono']['stock_tail']
                           for p in range(pairs) if rows[p][str(primary)]['retained']], dtype=float)
    if len(stock_diff) >= 2:
        g4_test = contrast(stock_diff)
        G4 = bool(g4_test['mean'] > 0 and g4_test['p_one_sided'] < ALPHA)
    else:
        g4_test = None
        G4 = False

    det_pass = True if pilot else bool(det['pass'])
    retention_ok = retained_primary >= min_retained
    validity = bool(g0_all and G3 and G4 and det_pass)
    void = not (validity and retention_ok)
    if void:
        codes = 'void'
    else:
        codes = 'I5' if (primary_C_pass and primary_U_pass) else ('I4' if primary_C_pass else 'none')

    klass = collections.Counter()
    for row in rows:
        e = row[str(primary)]
        if not e['retained']:
            klass['excluded (extinction)'] += 1
        elif e['live']['flagged']:
            klass['attending other'] += 1
        elif row['mirror']['flagged']:
            klass['us (echo)'] += 1
        else:
            klass['indifferent'] += 1

    extinction = {str(C): {'live_extinct': sum(1 for p in range(pairs) if res[('P', p, C, True)]['stats']['extinct_at'] is not None),
                           'mono_extinct': sum(1 for p in range(pairs) if res[('P', p, C, False)]['stats']['extinct_at'] is not None)}
                  for C in ceilings}
    out = {'what': 'STEP B (SPEC_STEP_B_REG.md): does Amelia read the population as an attending other?' if not pilot else
                   'PILOT: development only; no result enters a study',
           'pairs': pairs, 'T': T, 'ceilings': list(ceilings), 'primary_ceiling': primary,
           'retention': {'min_prefix_ticks': min_prefix, 'min_retained': min_retained, 'retained_at_primary': retained_primary},
           'extinctions': extinction,
           'gates': {'G0_bookkeeping_all_runs': bool(g0_all),
                     'G3_validity': G3, 'G3_detail': {'mirror_flagged': mirror_flags, 'mirror_required': mirror_min,
                                                      'noise_flagged': noise_flags, 'noise_allowed': noise_max, 'control_U': ctrl},
                     'G4_channel': {'stock_live_minus_mono_on_retained_pairs': g4_test, 'pass': G4},
                     'G1_G2_determinism_pass': det_pass},
           'tests': tests,
           'holm': {'C_primary_decision': bool(dec[0]), 'U_primary_decision': bool(dec[1]), 'p_C': pC, 'p_U': pU},
           'primary_C_pass': primary_C_pass, 'primary_U_pass': primary_U_pass,
           'void': bool(void), 'code': codes,
           'class_counts_primary': dict(klass),
           'rows': rows, 'environment': environment() if not pilot else None,
           'seconds': round(time.time() - t0)}
    with open(os.path.join(HERE, out_name), 'w') as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps({k: out[k] for k in ('retention', 'extinctions', 'gates', 'holm', 'primary_C_pass', 'primary_U_pass', 'void', 'code',
                                          'class_counts_primary')}, indent=1, default=float))
    return out


def pilot():
    """DEVELOPMENT ONLY: the same code on a short run (2 pairs, 3,000 ticks). Writes determinism_pilot.json and PILOT_STEPB.json."""
    determinism(T=3000, out_name='determinism_pilot.json', C=PRIMARY_C)
    return test(T=3000, pairs=2, ceilings=CEILINGS, primary=PRIMARY_C, out_name='PILOT_STEPB.json', pilot=True)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'determinism': determinism, 'test': test, 'pilot': pilot}.get(cmd, lambda: print(__doc__))()
