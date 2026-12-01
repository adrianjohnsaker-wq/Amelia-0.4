"""CYBERANIMA-1 run 2: the engine dyad, per-action streams, and the controls (SPEC_RUN_B.md sections 7 and 8).
  python3 runb_engine.py determinism   -> determinism_b.json   (Z: the live run of replicate 0 repeated)
  python3 runb_engine.py calibrate     -> calibration_b.json   (sets L*, from calibration seeds only)
  python3 runb_engine.py test          -> engine_b_results.json (32 test replicates; refuses unless the two above are on disk)
The engine is read from the local Orange clone (GitHub has blocked that repository). Raw per-action streams are written
outside the repositories (DATA_DIR); the committed JSON carries their SHA-256 so they can be checked against a re-run."""
import hashlib, json, os, random, resource, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get('CYBERANIMA_ENGINE', '/home/user/cyberanima1-wt/experiments/cybergothic/can2/engine_r7')
DATA_DIR = os.environ.get('CYBERANIMA_RUN_B_DATA', '/home/user/cyberanima1_run_b_data')
sys.path.insert(0, ENGINE)
sys.path.insert(0, HERE)
from pilot_stop_screen import create_world            # noqa: E402  (the engine's own world constructor)
from digit_world import DigitWorld                    # noqa: E402
from runb_lib import directional_gain, s0, time_lag_mi  # noqa: E402
from runb_control import mirror                       # noqa: E402  (the same definition as the positive control)
from runb_lib import binom_upper                      # noqa: E402

K = 2000
MODES = ('live', 'delayed', 'shuffled', 'uncued')
TEST_REPS = 32
CAL_REPS = 8
LAG_GRID = (20, 30, 40, 60, 80, 100)
LAG_TOL = 0.005


class ActingWorld(DigitWorld):
    """The engine's world, recording the time and zone of each act (each action the engine makes)."""
    def __init__(self, config, entropy, populate=True):
        self.rec_t = []
        self.rec_z = []
        super().__init__(config, entropy, populate=populate)

    def act(self, agent):
        self.rec_t.append(self.now)
        self.rec_z.append(agent.zone)
        return super().act(agent)


def own_corpses(w, i0):
    cs = [(e['zone'], e['genome']) for e in w.log[i0:] if e['event'] == 'corpse' and e.get('cause') != 'import']
    return cs, len(w.log)


def deliver(w, batch):
    for zone, genome in batch:
        w.corpse(zone, genome, 0, 'import')


def run_dyad(sP, sQ, mode, lag=None, rec_bP=None, rng=None):
    P = create_world(sP, cls=ActingWorld)
    Q = create_world(sQ, cls=ActingWorld)
    iP = iQ = 0
    bP = []
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        cp, iP = own_corpses(P, iP)
        cq, iQ = own_corpses(Q, iQ)
        deliver(P, cq)                                   # Q -> P, always live (as the pilot)
        if mode == 'live':
            deliver(Q, cp)
        elif mode == 'delayed':
            if k > lag:
                deliver(Q, rec_bP[k - 1 - lag])
        elif mode == 'shuffled':
            if k > 1:
                deliver(Q, rec_bP[rng.randrange(0, k - 1)])
        # uncued: no partner-to-target deliveries
        bP.append(cp)
    counts = {
        'acts_P': len(P.rec_t), 'acts_Q': len(Q.rec_t),
        'field_harvest_P': sum(1 for e in P.log if e['event'] == 'field_harvest'),
        'field_harvest_Q': sum(1 for e in Q.log if e['event'] == 'field_harvest'),
        'own_corpses_P': sum(len(c) for c in bP),
        'import_corpses_P': sum(1 for e in P.log if e['event'] == 'corpse' and e.get('cause') == 'import'),
        'import_corpses_Q': sum(1 for e in Q.log if e['event'] == 'corpse' and e.get('cause') == 'import'),
    }
    return {'tP': np.array(P.rec_t), 'zP': np.array(P.rec_z, dtype=np.int64),
            'tQ': np.array(Q.rec_t), 'zQ': np.array(Q.rec_z, dtype=np.int64), 'bP': bP, 'counts': counts}


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def engine_provenance():
    files = ['pilot_stop_screen.py', 'digit_world.py', 'assemblage.py', 'portable.py', 'legacy_engine.py', 'reactor.py']
    hashes = {}
    for f in files:
        p = os.path.join(ENGINE, f)
        if os.path.exists(p):
            with open(p, 'rb') as fh:
                hashes[f] = hashlib.sha256(fh.read()).hexdigest()
    try:
        head = subprocess.run(['git', '-C', os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ENGINE)))), 'rev-parse', 'HEAD'],
                              capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        head = None
    return {'engine_dir': ENGINE, 'orange_clone_head': head, 'file_sha256': hashes}


def write(name, obj):
    path = os.path.join(HERE, name)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1, default=float)
    return path


def determinism():
    a = run_dyad(47001, 47002, 'live')
    b = run_dyad(47001, 47002, 'live')
    same = {x: bool(np.array_equal(a[x], b[x])) for x in ('tP', 'zP', 'tQ', 'zQ')}
    out = {'what': 'Z: the live run of test replicate 0 repeated; arrays must be identical', 'seeds': [47001, 47002],
           'identical': same, 'pass': all(same.values()), 'hash_zP': sha(a['zP']), 'hash_zQ': sha(a['zQ']),
           'peak_rss_mb': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
           'provenance': engine_provenance()}
    print(json.dumps({k: out[k] for k in ('identical', 'pass')}))
    return write('determinism_b.json', out)


def calibrate():
    rng = np.random.default_rng(51000)
    rows = {L: [] for L in LAG_GRID}
    for r in range(CAL_REPS):
        R = run_dyad(48001 + 2 * r, 48002 + 2 * r, 'live')
        for L in LAG_GRID:
            rows[L].append(time_lag_mi(R['tP'], R['zP'], float(L), rng))
        print('calibration replicate', r, 'done', flush=True)
    means = {L: float(np.mean([x['corrected'] for x in rows[L]])) for L in LAG_GRID}
    qualifies = [L for L in LAG_GRID if means[L] <= LAG_TOL]
    Lstar = qualifies[0] if qualifies else LAG_GRID[-1]
    out = {'what': 'memory of the partner emission at lags in intervals, bias-corrected, calibration seeds only',
           'calibration_seeds': 'P 48001 + 2r, Q 48002 + 2r, r = 0..7', 'tolerance_bits': LAG_TOL,
           'per_lag_mean_corrected_bits': means, 'per_lag_replicates': {str(L): rows[L] for L in LAG_GRID},
           'L_star_intervals': Lstar, 'none_qualifies': not qualifies, 'provenance': engine_provenance()}
    print('L* =', Lstar, 'means', {L: round(v, 5) for L, v in means.items()})
    return write('calibration_b.json', out)


def replicate_test(r):
    sP, sQ = 47001 + 2 * r, 47002 + 2 * r
    with open(os.path.join(HERE, 'calibration_b.json')) as f:
        Lstar = json.load(f)['L_star_intervals']
    t0 = time.time()
    runs = {'live': run_dyad(sP, sQ, 'live')}
    runs['delayed'] = run_dyad(sP, sQ, 'delayed', lag=Lstar, rec_bP=runs['live']['bP'])
    runs['shuffled'] = run_dyad(sP, sQ, 'shuffled', rec_bP=runs['live']['bP'], rng=random.Random(7 + r))
    runs['uncued'] = run_dyad(sP, sQ, 'uncued')
    res = {'replicate': r, 'seeds': [sP, sQ], 'L_star_intervals': Lstar, 'modes': {}, 'invariants': {}, 'hashes': {}}
    for m in MODES:
        R = runs[m]
        res['modes'][m] = {'forward': directional_gain(R['tQ'], R['zQ'], R['tP'], R['zP']),
                           'reverse': directional_gain(R['tP'], R['zP'], R['tQ'], R['zQ']),
                           'counts': R['counts']}
        c = R['counts']
        res['invariants'][m] = {'acts_equal_field_harvest_P': c['acts_P'] == c['field_harvest_P'],
                                'acts_equal_field_harvest_Q': c['acts_Q'] == c['field_harvest_Q'],
                                'times_nondecreasing_P': bool(np.all(np.diff(R['tP']) >= 0)),
                                'times_nondecreasing_Q': bool(np.all(np.diff(R['tQ']) >= 0)),
                                'zones_in_range': bool(R['zP'].min() >= 0 and R['zP'].max() <= 9 and R['zQ'].min() >= 0 and R['zQ'].max() <= 9)}
        res['hashes'][m] = {x: sha(R[x]) for x in ('tP', 'zP', 'tQ', 'zQ')}
    L = runs['live']
    res['validity'] = {'mirror_rev': directional_gain(L['tQ'], mirror(L['zQ'], 2), L['tQ'], L['zQ']),
                       'noise_fwd': None, 'noise_rev': None}
    zN = np.random.default_rng(49000 + r).integers(0, 10, len(L['tQ']))
    res['validity']['noise_fwd'] = directional_gain(L['tQ'], L['zQ'], L['tQ'], zN)
    res['validity']['noise_rev'] = directional_gain(L['tQ'], zN, L['tQ'], L['zQ'])
    rng = np.random.default_rng(50000 + r)
    res['S0'] = {'P': s0(L['zP'], rng), 'Q': s0(L['zQ'], rng)}
    os.makedirs(DATA_DIR, exist_ok=True)
    np.savez_compressed(os.path.join(DATA_DIR, f'rep{r:02d}.npz'),
                        **{f'{m}_{x}': runs[m][x] for m in MODES for x in ('tP', 'zP', 'tQ', 'zQ')}, noise_zN=zN)
    res['seconds'] = round(time.time() - t0)
    print('replicate', r, 'done in', res['seconds'], 's', flush=True)
    return res


def test():
    with open(os.path.join(HERE, 'positive_control_b.json')) as f:
        ctrl = json.load(f)
    if not ctrl.get('pass'):
        raise SystemExit('refused: the synthetic positive control did not pass (SPEC section 6)')
    with open(os.path.join(HERE, 'calibration_b.json')) as f:
        cal = json.load(f)
    with open(os.path.join(HERE, 'determinism_b.json')) as f:
        det = json.load(f)
    if not det.get('pass'):
        raise SystemExit('refused: the determinism check did not pass')
    if 'L_star_intervals' not in cal:
        raise SystemExit('refused: no calibration')
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        reps = list(ex.map(replicate_test, range(TEST_REPS)))
    out = {'what': 'run 2, option (b): engine dyad, per-action streams, run-2 predictor (SPEC_RUN_B.md); not registered',
           'test_seeds': 'P 47001 + 2r, Q 47002 + 2r, r = 0..31', 'intervals': K, 'dose': 1,
           'L_star_intervals': cal['L_star_intervals'], 'replicates': reps, 'provenance': engine_provenance(),
           'seconds': round(time.time() - t0)}
    print('written', write('engine_b_results.json', out))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'determinism':
        determinism()
    elif cmd == 'calibrate':
        calibrate()
    elif cmd == 'test':
        test()
    else:
        raise SystemExit(__doc__)
