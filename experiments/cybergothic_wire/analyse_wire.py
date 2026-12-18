"""Analysis for WIRE-1 (see REGISTRATION.md).  numpy only; imports SOLAR-1's frozen helpers (pava, crossing, rng_for, holm).
usage: analyse_wire.py RESULTS [--out FILE] [--label L]
Arms (paired by seed): canonical, closed, syz_kept, syz_broken.  S50 = isotonic (PAVA) crossing of 0.5 over S 0.8 .. 1.6.  Burden S in {2.0, 3.0}.
Claims (Holm step-down at 0.05 over three, two-sided):
  W1  S50(syz_broken) - S50(syz_kept)        syzygy edges matter: breaking them versus keeping them
  W2  S50(syz_kept)   - S50(canonical)       is there canonical advantage beyond the ten syzygy edges
  W3  S50(closed)     - S50(canonical)       SOLAR-2's SC2 on new seeds (sign flipped: positive = canonical needs less supply)
Secondary: S50 for every pair, meltdowns, flights, catastrophes, deaths and births per arm at the plateau; per-S survival."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import pava, crossing, rng_for, holm

B = 20000
GRID = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6]
BURDEN_S = [2.0, 3.0]
ARMS = ('canonical', 'closed', 'syz_kept', 'syz_broken')
MEASURES = ('meltdowns', 'flights', 'catastrophes', 'deaths', 'births_window')


def read(path): return json.loads(lzma.decompress(open(path, 'rb').read()))


def build(rows):
    Ss = sorted({r['S'] for r in rows}); seeds = sorted({r['seed'] for r in rows})
    for S in GRID + BURDEN_S: assert S in Ss, f'S={S} missing'
    z = {a: {k: np.full((len(Ss), len(seeds)), np.nan) for k in ('surv',) + MEASURES} for a in ARMS}
    for r in rows:
        if r['arm'] not in z: continue
        i, j = Ss.index(r['S']), seeds.index(r['seed'])
        z[r['arm']]['surv'][i, j] = r['survived']
        for k in MEASURES: z[r['arm']][k][i, j] = r[k]
    for a in ARMS: assert not np.isnan(z[a]['surv']).any(), 'missing cells in arm ' + a
    return Ss, seeds, z


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='wire-1-v1')
    a = ap.parse_args()
    Ss, seeds, z = build(read(a.results))
    n = len(seeds); gi = [Ss.index(s) for s in GRID]; bi = [Ss.index(s) for s in BURDEN_S]
    out = dict(S_grid=GRID, burden_S=BURDEN_S, n_seeds=n, seeds=[seeds[0], seeds[-1]], arms={})
    def s50(arm, idx): return crossing(GRID, pava(z[arm]['surv'][gi][:, idx].mean(1)), 0.5)[0]
    def burden(arm, k, idx): return z[arm][k][bi][:, idx].mean()
    rng = rng_for(a.label)
    idxs = [rng.integers(0, n, n) for _ in range(B)]
    allidx = np.arange(n)
    for arm in ARMS:
        c, f = crossing(GRID, pava(z[arm]['surv'][gi].mean(1)), 0.5)
        d = dict(S50=c, S50_flag=f, survival_by_S={str(S): float(z[arm]['surv'][i].mean()) for i, S in enumerate(Ss)})
        for k in MEASURES: d['burden_' + k] = float(burden(arm, k, allidx))
        out['arms'][arm] = d
    bS = {arm: np.array([s50(arm, ix) for ix in idxs]) for arm in ARMS}
    bB = {(arm, k): np.array([burden(arm, k, ix) for ix in idxs]) for arm in ARMS for k in MEASURES}
    def two(d): return float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1)))
    def ci(d): return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    def contrast(x, y):
        d = bS[x] - bS[y]; return dict(estimate=out['arms'][x]['S50'] - out['arms'][y]['S50'], ci=ci(d), p=two(d))
    claims = {'W1_S50_syz_broken_minus_syz_kept': contrast('syz_broken', 'syz_kept'),
              'W2_S50_syz_kept_minus_canonical': contrast('syz_kept', 'canonical'),
              'W3_S50_closed_minus_canonical': contrast('closed', 'canonical')}
    pv = {'W1': claims['W1_S50_syz_broken_minus_syz_kept']['p'], 'W2': claims['W2_S50_syz_kept_minus_canonical']['p'], 'W3': claims['W3_S50_closed_minus_canonical']['p']}
    expl = {}
    for i, x in enumerate(ARMS):
        for y in ARMS[i + 1:]:
            expl[f'S50_{x}_minus_{y}'] = contrast(x, y)
            for k in ('meltdowns', 'flights'):
                d = bB[(x, k)] - bB[(y, k)]
                expl[f'{k}_{x}_minus_{y}'] = dict(estimate=out['arms'][x]['burden_' + k] - out['arms'][y]['burden_' + k], ci=ci(d))
    for arm in ARMS: out['arms'][arm]['S50_ci'] = ci(bS[arm])
    out['claims'] = claims; out['holm'] = holm(pv); out['holm_family_size'] = len(pv); out['exploratory'] = expl
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)


if __name__ == '__main__':
    main()
