"""EXPLORATORY, POST HOC (after run 2's verdict; not part of it). Tests whether run 2's positive forward baseline comes from
a shared zone-by-time profile that circular-shift surrogates do not remove.
A. Sign and one-sample tests on run 2's forward gains (from analysis_b.json).
B. Whether zone profiles over model time (50-unit bins) are shared across worlds (isolated pairs, 16 replicates).
C1. Forward and reverse gains on the isolated pairs, with run 2's circular-shift surrogates and with time-binned permutation
    surrogates (zones permuted within each 50-unit bin, times kept). The circular version must reproduce run 2's definition.
C2. Forward gains of all four modes of the 32 test replicates (from the saved streams), with time-binned surrogates, beside
    the circular-shift values stored in run 2, and the paired contrasts under the time-binned null.
Output: diagnostics_b.json. Labelled exploratory; nothing here replaces run 2's verdict."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from runb_lib import ZONES, LN2, cumulative, window_freqs, train_losses, binom_upper

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('CYBERANIMA_RUN_B_DATA', '/home/user/cyberanima1_run_b_data')
BIN = 50.0
NB = 40
MODES = ['live', 'delayed', 'shuffled', 'uncued']


def gains_with_surrogates(tT, zT, tS, zS_obs, zS_surr):
    tT = np.asarray(tT, float); tS = np.asarray(tS, float); zT = np.asarray(zT, int)
    n = len(zT)
    own = np.hstack([np.ones((n, 1)), window_freqs(cumulative(zT), np.arange(n))])
    idx = np.searchsorted(tS, tT, side='left')
    lists = [zS_obs] + list(zS_surr)
    part = np.stack([window_freqs(cumulative(z), idx) for z in lists])
    X = np.concatenate([np.broadcast_to(own, (len(lists), n, own.shape[1])), part], axis=2)
    l_joint = train_losses(X, zT)
    l_own = train_losses(own[None], zT)[0]
    gains = (l_own[None, :] - l_joint).mean(axis=1) / LN2
    return float(gains[0]), gains[1:]


def circ_surr(zS, n=20):
    nS = len(zS)
    return [np.roll(zS, -int(round((s + 1) * nS / (n + 1)))) for s in range(n)]


def bin_perm_surr(tS, zS, rng, n=20):
    b = np.minimum((np.asarray(tS) // BIN).astype(int), NB - 1)
    out = []
    for _ in range(n):
        z = np.array(zS, copy=True)
        for k in range(NB):
            ids = np.where(b == k)[0]
            if len(ids) > 1:
                z[ids] = rng.permutation(zS[ids])
        out.append(z)
    return out


def stats(tT, zT, tS, zS, kind, rng):
    surr = circ_surr(zS) if kind == 'circular' else bin_perm_surr(tS, zS, rng)
    g0, gs = gains_with_surrogates(tT, zT, tS, zS, surr)
    return {'g0': g0, 'corrected': g0 - float(gs.mean()), 'flagged': bool(g0 > gs.max())}


def profile(t, z):
    b = np.minimum((np.asarray(t) // BIN).astype(int), NB - 1)
    M = np.zeros((NB, ZONES))
    np.add.at(M, (b, np.asarray(z, int)), 1)
    M = M / np.maximum(M.sum(axis=1, keepdims=True), 1)
    return M.ravel()


def c1_job(r):
    import runb_isolated as I
    R = I.run_isolated(47001 + 2 * r, 47002 + 2 * r)
    rng = np.random.default_rng(60000 + r)
    out = {'replicate': r, 'profile_P': profile(R['tP'], R['zP']).tolist(), 'profile_Q': profile(R['tQ'], R['zQ']).tolist()}
    for kind in ('circular', 'binned'):
        out[f'forward_{kind}'] = stats(R['tQ'], R['zQ'], R['tP'], R['zP'], kind, rng)
        out[f'reverse_{kind}'] = stats(R['tP'], R['zP'], R['tQ'], R['zQ'], kind, rng)
    return out


def c2_job(r):
    d = np.load(os.path.join(DATA, f'rep{r:02d}.npz'))
    rng = np.random.default_rng(61000 + r)
    out = {'replicate': r}
    for m in MODES:
        tP, zP, tQ, zQ = d[f'{m}_tP'], d[f'{m}_zP'], d[f'{m}_tQ'], d[f'{m}_zQ']
        out[m] = {'circular_recomputed': stats(tQ, zQ, tP, zP, 'circular', rng),
                  'binned': stats(tQ, zQ, tP, zP, 'binned', rng)}
    return out


def one_sample(x):
    x = np.asarray(x, float); n = len(x); sd = x.std(ddof=1)
    return {'mean': float(x.mean()), 't': float(x.mean() / (sd / math.sqrt(n))), 'positive_in': int((x > 0).sum()), 'n': n}


if __name__ == '__main__':
    a = json.load(open(os.path.join(HERE, 'analysis_b.json')))
    e = json.load(open(os.path.join(HERE, 'engine_b_results.json')))
    out = {'label': 'EXPLORATORY, POST HOC; not part of the verdict'}
    # A
    A = {}
    C = {m: a['per_replicate_forward_corrected'][m] for m in MODES}
    A['forward_one_sample'] = {m: one_sample(C[m]) for m in MODES}
    A['sign_vs_uncued'] = {'live_above': int(sum(np.array(C['live']) > np.array(C['uncued']))), 'of': len(C['live']),
                           'one_sided_p': binom_upper(int(sum(np.array(C['live']) > np.array(C['uncued']))), len(C['live']), 0.5)}
    out['A_run2_tests'] = A
    with ProcessPoolExecutor(max_workers=4) as ex:
        c1 = list(ex.map(c1_job, range(16)))
        c2 = list(ex.map(c2_job, range(32)))
    # B: shared zone profiles across worlds (isolated pairs)
    PP = np.array([x['profile_P'] for x in c1]); QQ = np.array([x['profile_Q'] for x in c1])
    allp = np.vstack([PP, QQ])
    corr = np.corrcoef(allp)
    k = len(c1)
    same = [corr[i, k + i] for i in range(k)]
    cross = [corr[i, k + j] for i in range(k) for j in range(k) if i != j]
    worlds = [corr[i, j] for i in range(2 * k) for j in range(2 * k) if i < j and not (i < k and j == i + k)]
    out['B_profiles_isolated'] = {'same_replicate_P_Q_mean_corr': float(np.mean(same)),
                                  'different_replicate_P_Q_mean_corr': float(np.mean(cross)),
                                  'all_pairs_mean_corr': float(np.mean(worlds))}
    # C1: isolated pairs under both nulls
    C1 = {}
    for key in ('forward_circular', 'reverse_circular', 'forward_binned', 'reverse_binned'):
        C1[key] = one_sample([x[key]['corrected'] for x in c1])
        C1[key + '_flag_count'] = int(sum(x[key]['flagged'] for x in c1))
    out['C1_isolated'] = C1
    # C2: four modes of the test replicates, binned null, and the circular recomputation check
    C2 = {}
    for m in MODES:
        C2[m] = {'binned': one_sample([x[m]['binned']['corrected'] for x in c2]),
                 'binned_flag_count': int(sum(x[m]['binned']['flagged'] for x in c2)),
                 'circular_recomputed_mean': float(np.mean([x[m]['circular_recomputed']['corrected'] for x in c2])),
                 'circular_stored_mean': float(np.mean(C[m]))}
    out['C2_test_modes'] = C2
    out['C2_reproduction_max_abs_diff'] = float(max(abs(x[m]['circular_recomputed']['corrected'] - C[m][x['replicate']])
                                                    for x in c2 for m in MODES))
    contrasts = {}
    for d in ('delayed', 'shuffled', 'uncued'):
        diff = np.array([x['live']['binned']['corrected'] - x[d]['binned']['corrected'] for x in c2])
        contrasts[d] = one_sample(diff)
        contrasts[d]['live_above_in'] = int((diff > 0).sum())
    out['C2_live_minus_control_binned'] = contrasts
    with open(os.path.join(HERE, 'diagnostics_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('A_run2_tests', 'B_profiles_isolated', 'C1_isolated', 'C2_test_modes',
                                          'C2_reproduction_max_abs_diff', 'C2_live_minus_control_binned')}, indent=1))
