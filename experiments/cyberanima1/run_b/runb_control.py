"""CYBERANIMA-1 run 2: synthetic positive control of the run-2 predictor (SPEC_RUN_B.md section 6). Runs first; gates the engine.
  python3 runb_control.py            -> positive_control_b.json
Synthetic only: no engine. Seeds 90000 + r (distinct from every engine seed)."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb_lib import directional_gain, binom_upper

HERE = os.path.dirname(os.path.abspath(__file__))
T_UNITS = 2000.0
RATE = 21.0      # actions per unit time, as in the engine
STAY = 0.5       # persistence of a zone chain
PC = 0.6         # copy probability of a built contingency
LAG_UNITS = 20.0 # delayed-copy lag (beyond the 24-action window)
REPS = 24
DET_PCS = (0.02, 0.05, 0.1, 0.2)
DET_REPS = 8


def gen_partner(rng):
    nP = rng.poisson(RATE * T_UNITS)
    tP = np.sort(rng.uniform(0, T_UNITS, nP))
    zP = np.empty(nP, dtype=int)
    zP[0] = rng.integers(10)
    keep = rng.random(nP) < STAY
    draw = rng.integers(0, 10, nP)
    for i in range(1, nP):
        zP[i] = zP[i - 1] if keep[i] else draw[i]
    return tP, zP


def gen_target(mode, rng, tP, zP, tQ, pc):
    nQ = len(tQ)
    idx = np.searchsorted(tP, tQ, side='left')           # partner actions strictly before each target action
    idxL = np.searchsorted(tP, tQ - LAG_UNITS, side='left')
    zPperm = rng.permutation(zP) if mode == 'shuffled' else None
    keep = rng.random(nQ) < STAY
    draw = rng.integers(0, 10, nQ)
    coin = rng.random(nQ) < pc
    zQ = np.empty(nQ, dtype=int)
    zQ[0] = rng.integers(10)
    for j in range(1, nQ):
        cand = None
        if mode == 'live' and idx[j] > 0:
            cand = zP[idx[j] - 1]
        elif mode == 'shuffled' and idx[j] > 0:
            cand = zPperm[idx[j] - 1]
        elif mode == 'delayed' and idxL[j] > 0:
            cand = zP[idxL[j] - 1]
        if cand is not None and coin[j]:
            zQ[j] = cand
        elif keep[j]:
            zQ[j] = zQ[j - 1]
        else:
            zQ[j] = draw[j]
    return zQ


def mirror(z, d=2):
    out = np.empty_like(z)
    out[d:] = z[:-d]
    out[:d] = z[0]
    return out


def replicate(r):
    rng = np.random.default_rng(90000 + r)
    tP, zP = gen_partner(rng)
    tQ = np.sort(rng.uniform(0, T_UNITS, rng.poisson(RATE * T_UNITS)))
    res = {'replicate': r}
    zL = None
    for mode in ('live', 'uncued', 'shuffled', 'delayed'):
        zQ = gen_target(mode, rng, tP, zP, tQ, PC)
        if mode == 'live':
            zL = zQ
        res[mode + '_fwd'] = directional_gain(tQ, zQ, tP, zP)
    res['mirror_rev'] = directional_gain(tQ, mirror(zL), tQ, zL)
    zN = rng.integers(0, 10, len(tQ))
    res['noise_fwd'] = directional_gain(tQ, zL, tQ, zN)
    res['noise_rev'] = directional_gain(tQ, zN, tQ, zL)
    return res


def detect(job):
    pc, r = job
    rng = np.random.default_rng(91000 + r + int(pc * 1000))
    tP, zP = gen_partner(rng)
    tQ = np.sort(rng.uniform(0, T_UNITS, rng.poisson(RATE * T_UNITS)))
    zQ = gen_target('live', rng, tP, zP, tQ, pc)
    g = directional_gain(tQ, zQ, tP, zP)
    return pc, g['flagged'], g['corrected']


if __name__ == '__main__':
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        reps = list(ex.map(replicate, range(REPS)))
        det_jobs = [(pc, r) for pc in DET_PCS for r in range(DET_REPS)]
        det = list(ex.map(detect, det_jobs))
    out = {'parameters': {'T_units': T_UNITS, 'rate': RATE, 'stay': STAY, 'PC': PC, 'lag_units': LAG_UNITS,
                          'replicates': REPS, 'seeds': '90000 + r', 'null_rate': 1 / 21},
           'per_replicate': reps}
    summary = {}
    for key in ('live_fwd', 'uncued_fwd', 'shuffled_fwd', 'delayed_fwd', 'mirror_rev', 'noise_fwd', 'noise_rev'):
        k = sum(1 for r in reps if r[key]['flagged'])
        summary[key] = {'flagged': k, 'of': REPS, 'share': k / REPS,
                        'mean_corrected_bits': float(np.mean([r[key]['corrected'] for r in reps])),
                        'binom_upper_p_vs_1_over_21': binom_upper(k, REPS, 1 / 21)}
    out['summary'] = summary
    crit = {
        'live_fwd_flagged_at_least_22_of_24': summary['live_fwd']['flagged'] >= 22,
        'mirror_rev_flagged_at_least_22_of_24': summary['mirror_rev']['flagged'] >= 22,
    }
    for key in ('uncued_fwd', 'shuffled_fwd', 'delayed_fwd', 'noise_fwd', 'noise_rev'):
        crit[key + '_indifferent'] = summary[key]['binom_upper_p_vs_1_over_21'] > 0.05
    out['criteria'] = crit
    out['pass'] = bool(all(crit.values()))
    detection = {}
    for pc in DET_PCS:
        rows = [(f, c) for p, f, c in det if p == pc]
        detection[str(pc)] = {'flagged': sum(f for f, _ in rows), 'of': DET_REPS,
                              'mean_corrected_bits': float(np.mean([c for _, c in rows]))}
    out['detectability_live_fwd'] = detection
    out['seconds'] = round(time.time() - t0)
    path = os.path.join(HERE, 'positive_control_b.json')
    with open(path, 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({'pass': out['pass'], 'criteria': crit, 'summary': {k: (v['flagged'], round(v['binom_upper_p_vs_1_over_21'], 4)) for k, v in summary.items()},
                      'detectability': detection, 'seconds': out['seconds']}, indent=1))
    print('written', path)
