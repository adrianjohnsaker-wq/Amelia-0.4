"""Analysis for BASE-3 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling for all contrasts); label base-3-v1-<topology>.  All at 240 units.
Holm step-down at 0.05 over twelve, two-sided: for each pair below, founder-lineage entropy (E) and living hosts (L):
  A wide100 - one100        (spread, same share)         B wide100 - local100       (spread, same share)
  C wide100 - wide50        (dose, same spread)          D wide200 - wide100        (dose, same spread)
  E wide50 - natural        (route: plane vs vault, near-matched dose)       F one100 - natural   (same share as wide100, no spread, against the vault)
Interval claims (not Holm-tested): spread is 'not a carrier' if the 95% intervals of A and B for L lie inside +-5 hosts and for E inside +-0.15 nats.
Secondary, untested: wide100 and wide200 and wide50 and local100 and one100 minus heatnone; realised doses (energy dispersed or released); energy and heat held at 240; lineages; extinct share."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; ARMS = ('natural', 'heatnone', 'wide50', 'wide100', 'wide200', 'local100', 'one100')
PAIRS = {'A_wide100_one100': ('wide100', 'one100'), 'B_wide100_local100': ('wide100', 'local100'), 'C_wide100_wide50': ('wide100', 'wide50'),
         'D_wide200_wide100': ('wide200', 'wide100'), 'E_wide50_natural': ('wide50', 'natural'), 'F_one100_natural': ('one100', 'natural')}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, k, t='240': np.array([r['arms'][arm][t][k] for r in rows], float)
    holm_stats = {}
    for name, (p, q) in PAIRS.items():
        holm_stats[name + '_E'] = X(p, 'entropy') - X(q, 'entropy'); holm_stats[name + '_L'] = X(p, 'living') - X(q, 'living')
    other = {}
    for arm in ARMS:
        if arm != 'heatnone':
            other[arm + '_minus_heatnone_L'] = X(arm, 'living') - X('heatnone', 'living'); other[arm + '_minus_heatnone_E'] = X(arm, 'entropy') - X('heatnone', 'entropy')
        other[arm + '_energy'] = X(arm, 'energy'); other[arm + '_heat'] = X(arm, 'heat'); other[arm + '_lineages'] = X(arm, 'lineages')
        other[arm + '_extinct'] = (X(arm, 'living') == 0).astype(float)
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for name in ('A_wide100_one100', 'B_wide100_local100'):
        c = out['contrasts']; c[name + '_L']['inside_pm5'] = bool(c[name + '_L']['ci'][0] > -5 and c[name + '_L']['ci'][1] < 5); c[name + '_E']['inside_pm015'] = bool(c[name + '_E']['ci'][0] > -.15 and c[name + '_E']['ci'][1] < .15)
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, k, t).mean()) for k in ('living', 'lineages', 'entropy', 'energy', 'heat', 'pool')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['flow'] = {k: float(np.mean([r['arms'][arm]['flow'][k] for r in rows])) for k in ('salvaged', 'released', 'dispersed', 'reconstituted', 'meltdown_deaths')}
        out['arm_means'][arm]['extinct_by_240'] = int((X(arm, 'living') == 0).sum())
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
