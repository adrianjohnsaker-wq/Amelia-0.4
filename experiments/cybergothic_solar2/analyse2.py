"""Analysis for SOLAR-2 (see REGISTRATION.md).  numpy only; imports SOLAR-1's frozen helpers (pava, crossing, rng_for, holm).

usage: analyse2.py RESULTS [--out FILE] [--label L]
All five arms come from one results file (seeds shared, paired).  Seeds are resampled jointly across arms (seed-cluster bootstrap, 20,000).
Grid for S50: S 0.8 .. 1.6 (9 values).  Burden grid: S in {2.0, 3.0} (the plateau, where every arm survives); burden = per-world count averaged over those S.
Claims (Holm step-down at 0.05 over five p-values):
  SC1  S50(closed) - S50(open)                       two-sided
  SC2  S50(canonical) - S50(closed)                  two-sided
  SC3  meltdowns(open) - meltdowns(closed)           two-sided   (heat death)
  SC4  flights(open) - flights(closed)               two-sided   (line of flight)
  SC5  meltdowns: placebo_outside > open AND placebo_entrance > open   p = max of the two one-sided p
Exploratory: catastrophes, deaths, births in window, persisting innovations per birth, placebo S50, per-S curves.
"""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import pava, crossing, rng_for, holm

B = 20000
GRID = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6]
BURDEN_S = [2.0, 3.0]
ARMS = ('canonical', 'closed', 'open', 'placebo_outside', 'placebo_entrance')
MEASURES = ('meltdowns', 'flights', 'catastrophes', 'deaths', 'births_window', 'persisting')


def read(path): return json.loads(lzma.decompress(open(path, 'rb').read()))


def build(rows):
    Ss = sorted({r['S'] for r in rows}); seeds = sorted({r['seed'] for r in rows})
    for S in GRID + BURDEN_S: assert S in Ss, f'S={S} missing'
    shape = (len(Ss), len(seeds))
    z = {a: {k: np.full(shape, np.nan) for k in ('surv',) + MEASURES} for a in ARMS}
    for r in rows:
        if r['arm'] not in z: continue
        i, j = Ss.index(r['S']), seeds.index(r['seed'])
        z[r['arm']]['surv'][i, j] = r['survived']
        for k in MEASURES: z[r['arm']][k][i, j] = r[k]
    for a in ARMS:
        assert not np.isnan(z[a]['surv']).any(), 'missing cells in arm ' + a
    return Ss, seeds, z


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='solar-2-v1')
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
        iso = pava(z[arm]['surv'][gi].mean(1)); c, f = crossing(GRID, iso, 0.5)
        d = dict(S50=c, S50_flag=f, survival_by_S={str(S): float(z[arm]['surv'][i].mean()) for S, i in zip(Ss, range(len(Ss)))})
        for k in MEASURES: d['burden_' + k] = float(burden(arm, k, allidx))
        d['per_S_means'] = {k: {str(S): float(z[arm][k][i].mean()) for S, i in zip(Ss, range(len(Ss)))} for k in ('meltdowns', 'flights', 'catastrophes')}
        out['arms'][arm] = d
    bS = {arm: np.array([s50(arm, ix) for ix in idxs]) for arm in ARMS}
    bB = {(arm, k): np.array([burden(arm, k, ix) for ix in idxs]) for arm in ARMS for k in ('meltdowns', 'flights', 'catastrophes')}

    def two(d): return float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1)))
    def one_gt(d): return float(((d <= 0).sum() + 1) / (B + 1))        # H1: d > 0
    def ci(d): return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    claims, pv = {}, {}
    d = bS['closed'] - bS['open']; e = out['arms']['closed']['S50'] - out['arms']['open']['S50']
    claims['SC1_S50_closed_minus_open'] = dict(estimate=e, ci=ci(d), p=two(d)); pv['SC1'] = two(d)
    d = bS['canonical'] - bS['closed']; e = out['arms']['canonical']['S50'] - out['arms']['closed']['S50']
    claims['SC2_S50_canonical_minus_closed'] = dict(estimate=e, ci=ci(d), p=two(d)); pv['SC2'] = two(d)
    for tag, k in (('SC3', 'meltdowns'), ('SC4', 'flights')):
        d = bB[('open', k)] - bB[('closed', k)]; e = out['arms']['open']['burden_' + k] - out['arms']['closed']['burden_' + k]
        claims[f'{tag}_{k}_open_minus_closed'] = dict(estimate=e, ci=ci(d), p=two(d)); pv[tag] = two(d)
    ps = []; sub = {}
    for arm in ('placebo_outside', 'placebo_entrance'):
        d = bB[(arm, 'meltdowns')] - bB[('open', 'meltdowns')]; e = out['arms'][arm]['burden_meltdowns'] - out['arms']['open']['burden_meltdowns']
        sub[arm] = dict(estimate=e, ci=ci(d), p_one_sided=one_gt(d)); ps.append(one_gt(d))
    claims['SC5_meltdowns_placebo_minus_open'] = dict(parts=sub, p=float(max(ps))); pv['SC5'] = float(max(ps))
    # exploratory: closed vs placebo (equivalence is not claimed here) and the other measures
    expl = {}
    for arm in ('placebo_outside', 'placebo_entrance'):
        d = bS[arm] - bS['closed']; expl[f'S50_{arm}_minus_closed'] = dict(estimate=out['arms'][arm]['S50'] - out['arms']['closed']['S50'], ci=ci(d))
        d = bB[(arm, 'meltdowns')] - bB[('closed', 'meltdowns')]
        expl[f'meltdowns_{arm}_minus_closed'] = dict(estimate=out['arms'][arm]['burden_meltdowns'] - out['arms']['closed']['burden_meltdowns'], ci=ci(d))
    d = bB[('open', 'catastrophes')] - bB[('closed', 'catastrophes')]
    expl['catastrophes_open_minus_closed'] = dict(estimate=out['arms']['open']['burden_catastrophes'] - out['arms']['closed']['burden_catastrophes'], ci=ci(d))
    out['claims'] = claims; out['holm'] = holm(pv); out['holm_family_size'] = len(pv); out['exploratory'] = expl
    for arm in ARMS:
        out['arms'][arm]['S50_ci'] = ci(bS[arm])
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)


if __name__ == '__main__':
    main()
