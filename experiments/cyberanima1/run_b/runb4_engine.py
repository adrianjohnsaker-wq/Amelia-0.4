"""CYBERANIMA-1 run 4: the field-feed dyad and the focus-following measure (SPEC_RUN4.md sections 3, 5 and 6).
  python3 runb4_engine.py determinism   -> determinism_b4.json
  python3 runb4_engine.py gate2         -> gate2_b4.json (isolated calibration, uncued pairs, seeds 55001 + 2r)
  python3 runb4_engine.py test          -> run4_b.json (refuses unless determinism and Gates 1 and 2 pass)
Streams (zone, focus, interval per field-harvest event) are saved outside the repository (DATA_DIR)."""
import hashlib, json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb4_lib import last_focus_matrix, corrected, summarise, hit_rate

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('CYBERANIMA_RUN4_DATA', '/home/user/cyberanima1_run4_data')
K = E.K
CAP = 2.5


def feed(w, events):
    """Deposit the partner's harvests (zone, focus, intake) into this world's field, capped as the engine's own nourishment."""
    for z, f, i in events:
        w.field[z][f] = min(CAP, w.field[z][f] + i)


def run_feed(sP, sQ, mode, live=None, rng=None):
    P = E.create_world(sP, cls=E.ActingWorld)
    Q = E.create_world(sQ, cls=E.ActingWorld)
    iP = iQ = 0
    evP, evQ = [[] for _ in range(K)], [[] for _ in range(K)]
    for k in range(1, K + 1):
        P.advance(until_time=float(k))
        Q.advance(until_time=float(k))
        eP = [(e['zone'], e['focus'], e['intake']) for e in P.log[iP:] if e['event'] == 'field_harvest']
        eQ = [(e['zone'], e['focus'], e['intake']) for e in Q.log[iQ:] if e['event'] == 'field_harvest']
        iP, iQ = len(P.log), len(Q.log)
        evP[k - 1], evQ[k - 1] = eP, eQ
        if mode == 'live':
            feed(Q, eP)
            feed(P, eQ)
        elif mode == 'shuffled' and k > 1:
            j = rng.randrange(0, k - 1)
            feed(Q, live['evP'][j])
            feed(P, live['evQ'][j])
        # uncued: no feeds in either direction
    stream = {'evP': evP, 'evQ': evQ}
    counts = {'acts_P': len(P.rec_t), 'acts_Q': len(Q.rec_t),
              'harvest_P': sum(len(x) for x in evP), 'harvest_Q': sum(len(x) for x in evQ)}
    return stream, counts


def to_arrays(ev):
    k, z, f, i = [], [], [], []
    for kk, lst in enumerate(ev):
        for zz, ff, ii in lst:
            k.append(kk); z.append(zz); f.append(ff); i.append(ii)
    return np.array(k, np.int32), np.array(z, np.int8), np.array(f, np.int8), np.array(i, np.float64)


def sha(*arrs):
    h = hashlib.sha256()
    for a in arrs:
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def job(args):
    r, sP, sQ, modes = args
    out = {'replicate': r, 'seeds': [sP, sQ], 'modes': {}}
    live = None
    for mode in modes:
        rng = random.Random(7 + r) if mode == 'shuffled' else None
        stream, counts = run_feed(sP, sQ, mode, live=live, rng=rng)
        if mode == 'live':
            live = stream
        aP, aQ = to_arrays(stream['evP']), to_arrays(stream['evQ'])
        inv = {'acts_equal_harvest_P': counts['acts_P'] == counts['harvest_P'],
               'acts_equal_harvest_Q': counts['acts_Q'] == counts['harvest_Q'],
               'zones_in_range': bool(aP[1].min() >= 0 and aP[1].max() <= 9 and aQ[1].min() >= 0 and aQ[1].max() <= 9),
               'focus_in_range': bool(aP[2].min() >= 0 and aP[2].max() <= 2 and aQ[2].min() >= 0 and aQ[2].max() <= 2),
               'intake_nonnegative': bool(aP[3].min() >= 0 and aQ[3].min() >= 0)}
        out['modes'][mode] = {'counts': counts, 'invariants': inv, 'hash': sha(aP[0], aP[1], aP[2], aQ[0], aQ[1], aQ[2]),
                              'P': aP, 'Q': aQ, 'LP': last_focus_matrix(aP[0], aP[1], aP[2]),
                              'LQ': last_focus_matrix(aQ[0], aQ[1], aQ[2])}
    return out


def save_stream(res):
    os.makedirs(DATA_DIR, exist_ok=True)
    for m, d in res['modes'].items():
        np.savez_compressed(os.path.join(DATA_DIR, f"rep{res['replicate']:02d}_{m}.npz"),
                            Pk=d['P'][0], Pz=d['P'][1], Pf=d['P'][2], Qk=d['Q'][0], Qz=d['Q'][1], Qf=d['Q'][2])


def determinism():
    a, _ = run_feed(58001, 58002, 'live')
    b, _ = run_feed(58001, 58002, 'live')
    same = all(np.array_equal(x, y) for x, y in zip(to_arrays(a['evP']) + to_arrays(a['evQ']), to_arrays(b['evP']) + to_arrays(b['evQ'])))
    out = {'what': 'Z: live run of test replicate 0 repeated; the arrays must be identical', 'pass': bool(same)}
    with open(os.path.join(HERE, 'determinism_b4.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


def gate2():
    from concurrent.futures import ProcessPoolExecutor as PPE
    with PPE(max_workers=4) as ex:
        res = list(ex.map(job, [(r, 55001 + 2 * r, 55002 + 2 * r, ('uncued',)) for r in range(16)]))
    LP = [x['modes']['uncued']['LP'] for x in res]
    LQ = [x['modes']['uncued']['LQ'] for x in res]
    Cf = [corrected(res[r]['modes']['uncued']['Q'], LP, r)['corrected'] for r in range(16)]
    Cr = [corrected(res[r]['modes']['uncued']['P'], LQ, r)['corrected'] for r in range(16)]
    f, rv = summarise(Cf), summarise(Cr)
    gate = {'forward_abs_mean_below_0.0005': abs(f['mean']) < 0.0005, 'forward_abs_t_below_2': abs(f['t']) < 2}
    out = {'what': 'GATE 2: isolated calibration (uncued pairs), seeds 55001 + 2r, 55002 + 2r; SPEC_RUN4 section 5',
           'forward': f, 'reverse': rv, 'criteria': gate, 'gate2_pass': bool(all(gate.values())), 'C_forward': Cf}
    with open(os.path.join(HERE, 'gate2_b4.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({'forward': f, 'reverse': rv, 'criteria': gate, 'gate2_pass': out['gate2_pass']}, indent=1))


def gate2_fresh():
    """Amendment A1: Gate 2 repeated on 64 fresh isolated pairs (seeds 55101 + 2r, 55102 + 2r); criteria unchanged."""
    from concurrent.futures import ProcessPoolExecutor as PPE
    with PPE(max_workers=4) as ex:
        res = list(ex.map(job, [(r, 55101 + 2 * r, 55102 + 2 * r, ('uncued',)) for r in range(64)]))
    LP = [x['modes']['uncued']['LP'] for x in res]
    LQ = [x['modes']['uncued']['LQ'] for x in res]
    Cf = [corrected(res[r]['modes']['uncued']['Q'], LP, r)['corrected'] for r in range(64)]
    Cr = [corrected(res[r]['modes']['uncued']['P'], LQ, r)['corrected'] for r in range(64)]
    f, rv = summarise(Cf), summarise(Cr)
    gate = {'forward_abs_mean_below_0.0005': abs(f['mean']) < 0.0005, 'forward_abs_t_below_2': abs(f['t']) < 2}
    out = {'what': 'GATE 2 (Amendment A1): isolated calibration, 64 fresh pairs, seeds 55101 + 2r, 55102 + 2r; criteria unchanged',
           'forward': f, 'reverse': rv, 'criteria': gate, 'gate2_pass': bool(all(gate.values())), 'C_forward': Cf}
    with open(os.path.join(HERE, 'gate2_fresh_b4.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({'forward': f, 'reverse': rv, 'criteria': gate, 'gate2_pass': out['gate2_pass']}, indent=1))


def test():
    det = json.load(open(os.path.join(HERE, 'determinism_b4.json')))
    g1 = json.load(open(os.path.join(HERE, 'gate1_b4.json')))
    g2 = json.load(open(os.path.join(HERE, 'gate2_fresh_b4.json')))
    if not det['pass']:
        raise SystemExit('refused: determinism failed')
    if not g1['gate1_pass'] or not g2['gate2_pass']:
        raise SystemExit('refused: a gate did not pass')
    N = 96
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job, [(r, 58001 + 2 * r, 58002 + 2 * r, ('live', 'shuffled', 'uncued')) for r in range(N)]))
    for x in res:
        save_stream(x)
    C = {}
    for m in ('live', 'shuffled', 'uncued'):
        LP = [x['modes'][m]['LP'] for x in res]; LQ = [x['modes'][m]['LQ'] for x in res]
        C[m] = {'forward': [corrected(res[r]['modes'][m]['Q'], LP, r)['corrected'] for r in range(N)],
                'reverse': [corrected(res[r]['modes'][m]['P'], LQ, r)['corrected'] for r in range(N)],
                'observed_forward': [hit_rate(res[r]['modes'][m]['Q'], LP[r]) for r in range(N)]}
    d_primary = np.array(C['live']['forward']) - np.array(C['uncued']['forward'])
    d_shuffled = np.array(C['live']['forward']) - np.array(C['shuffled']['forward'])
    d_reverse = np.array(C['live']['reverse']) - np.array(C['uncued']['reverse'])
    def paired(d):
        s = summarise(d); t = s['t']
        s['one_sided_p_normal'] = float(0.5 * __import__('math').erfc(t / np.sqrt(2)))
        return s
    prim = paired(d_primary)
    decision = 'live exceeds uncued on the focus-following measure' if (prim['one_sided_p_normal'] < 0.05 and prim['mean'] > 0) else 'not established'
    invariants_ok = all(all(v for v in x['modes'][m]['invariants'].values()) for x in res for m in x['modes'])
    out = {'what': 'RUN 4 (SPEC_RUN4.md): field-feed dyad, focus-following measure, cross-replicate null; not registered',
           'replicates': N, 'seeds': 'P 58001 + 2r, Q 58002 + 2r', 'primary_forward_live_minus_uncued': prim,
           'secondary_forward_live_minus_shuffled': paired(d_shuffled), 'secondary_reverse_live_minus_uncued': paired(d_reverse),
           'hit_rates_observed_mean': {m: float(np.nanmean(C[m]['observed_forward'])) for m in C},
           'corrected_forward_mean': {m: float(np.mean(C[m]['forward'])) for m in C},
           'invariants_all_pass': bool(invariants_ok), 'void': bool(not invariants_ok),
           'decision': ('VOID' if not invariants_ok else decision), 'seconds': round(time.time() - t0),
           'per_replicate': {m: {'forward': C[m]['forward'], 'reverse': C[m]['reverse']} for m in C}}
    with open(os.path.join(HERE, 'run4_b.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in ('primary_forward_live_minus_uncued', 'corrected_forward_mean', 'hit_rates_observed_mean',
                                           'invariants_all_pass', 'decision')}, indent=1))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'determinism': determinism, 'gate2': gate2, 'gate2_fresh': gate2_fresh, 'test': test}.get(cmd, lambda: print(__doc__))()
