"""Analysis for PLACEBO-1 (see REGISTRATION.md).  numpy only; imports the frozen SOLAR-1 helpers (pava, crossing, rng_for, holm).

usage: analyse_placebo.py SOLAR1_RESULTS PLACEBO_RESULTS [--out FILE]
Grid: S 0.8..1.6 (9 values).  Arms closed and open come from the sealed SOLAR-1 file, placebo arms from the PLACEBO-1 file; seeds
186000001-186000096 are shared (paired).  Seeds are resampled jointly across all four arms.
Claims (Holm step-down at 0.05 over four p-values):
  PC1 S50(placebo_outside)  - S50(open) > 0       two-sided bootstrap p
  PC2 S50(placebo_entrance) - S50(open) > 0       two-sided bootstrap p
  PE1 |S50(closed) - S50(placebo_outside)|  < DELTA   TOST p = max of two one-sided bootstrap p
  PE2 |S50(closed) - S50(placebo_entrance)| < DELTA
"""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import pava, crossing, rng_for, holm

B = 20000
DELTA = 0.10
GRID = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6]
ARMS = ('closed', 'open', 'placebo_outside', 'placebo_entrance')


def read(path):
    return json.loads(lzma.decompress(open(path, 'rb').read()))


def build(solar_rows, placebo_rows):
    rows = [r for r in solar_rows if r['arm'] in ('closed', 'open')] + list(placebo_rows)
    rows = [r for r in rows if r['S'] in GRID]
    seeds = sorted({r['seed'] for r in rows if r['arm'] == 'closed'})
    surv = {a: np.full((len(GRID), len(seeds)), np.nan) for a in ARMS}
    capped = {a: np.zeros((len(GRID), len(seeds))) for a in ARMS}
    for r in rows:
        i, j = GRID.index(r['S']), seeds.index(r['seed']) if r['seed'] in seeds else None
        if j is None: continue
        surv[r['arm']][i, j] = r['survived']; capped[r['arm']][i, j] = r['cap_first'] is not None
    for a in ARMS:
        assert not np.isnan(surv[a]).any(), 'missing cells in arm ' + a
    return seeds, surv, capped


def s50(surv, idx):
    return crossing(GRID, pava(surv[:, idx].mean(1)), 0.5)[0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('solar'); ap.add_argument('placebo'); ap.add_argument('--out')
    ap.add_argument('--label', default='placebo-1-v1')
    a = ap.parse_args()
    seeds, surv, capped = build(read(a.solar), read(a.placebo))
    n = len(seeds); all_idx = np.arange(n)
    out = dict(S_grid=GRID, n_seeds=n, seeds=[seeds[0], seeds[-1]], delta=DELTA, arms={})
    for arm in ARMS:
        m = surv[arm].mean(1); iso = pava(m)
        c, f = crossing(GRID, iso, 0.5)
        out['arms'][arm] = dict(survival=m.tolist(), isotonic=iso.tolist(), S50=c, S50_flag=f,
                                cap_hit_fraction=capped[arm].mean(1).tolist())
    rng = rng_for(a.label + ':S50')
    boot = {arm: np.empty(B) for arm in ARMS}
    for b in range(B):
        idx = all_idx[rng.integers(0, n, n)]
        for arm in ARMS:
            boot[arm][b] = s50(surv[arm], idx)
    for arm in ARMS:
        out['arms'][arm]['S50_ci'] = [float(np.percentile(boot[arm], 2.5)), float(np.percentile(boot[arm], 97.5))]
    est = {arm: out['arms'][arm]['S50'] for arm in ARMS}

    def diff(x, y): return boot[x] - boot[y], est[x] - est[y]
    claims, pv = {}, {}
    for name, (x, y) in {'PC1_placebo_outside_minus_open': ('placebo_outside', 'open'),
                         'PC2_placebo_entrance_minus_open': ('placebo_entrance', 'open'),
                         'C1_check_closed_minus_open': ('closed', 'open')}.items():
        d, e = diff(x, y)
        p = min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))
        claims[name] = dict(estimate=float(e), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], p=float(p))
        if not name.startswith('C1'): pv[name.split('_')[0]] = float(p)
    for name, y in {'PE1_closed_minus_placebo_outside': 'placebo_outside', 'PE2_closed_minus_placebo_entrance': 'placebo_entrance'}.items():
        d, e = diff('closed', y)
        p_lo = ((d <= -DELTA).sum() + 1) / (B + 1)      # H0: diff <= -DELTA
        p_hi = ((d >= DELTA).sum() + 1) / (B + 1)       # H0: diff >= +DELTA
        p = float(max(p_lo, p_hi))
        claims[name] = dict(estimate=float(e), ci90=[float(np.percentile(d, 5)), float(np.percentile(d, 95))],
                            ci95=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], p_tost=p,
                            equivalent_within_delta=bool(np.percentile(d, 5) > -DELTA and np.percentile(d, 95) < DELTA))
        pv[name.split('_')[0]] = p
    out['claims'] = claims; out['holm'] = holm(pv); out['holm_family_size'] = len(pv)
    # exploratory: survival difference at each S, placebo minus closed and open minus closed (paired)
    out['survival_minus_closed'] = {arm: (surv[arm].mean(1) - surv['closed'].mean(1)).tolist() for arm in ARMS if arm != 'closed'}
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)


if __name__ == '__main__':
    main()
