"""Analysis for BASE-2 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling for all contrasts); label base-2-v1-<topology>.  All at 240 units.
Holm step-down at 0.05 over eighteen, two-sided: for each of homed, pooled, wide, fast, slow, heatnone, heatwide, minus natural: founder-lineage entropy (E) and living hosts (L) [fourteen];
wide minus pooled, and heatwide minus heatnone, each on E and L [four].  Interval claims (not Holm-tested): fast and slow are 'equivalent' to natural if the 95% interval of L lies inside +-5 hosts and of E inside +-0.15 nats.
Secondary, untested: lineages, extinct share, births, meltdown deaths, reinjections, energy and heat held by living hosts at 240, energy flows (salvaged, released, dispersed, reconstituted), and the dispersal descriptors (hosts and zones per 100 reinjections, median dwell)."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; ARMS = ('natural', 'homed', 'pooled', 'wide', 'fast', 'slow', 'heatnone', 'heatwide')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, k, t='240': np.array([r['arms'][arm][t][k] for r in rows], float)
    D = lambda arm, k: np.array([r['arms'][arm]['disp'][k] for r in rows], float)
    holm_stats = {}
    for arm in ARMS[1:]:
        holm_stats[arm + '_E'] = X(arm, 'entropy') - X('natural', 'entropy'); holm_stats[arm + '_L'] = X(arm, 'living') - X('natural', 'living')
    holm_stats['heatwide_minus_heatnone_E'] = X('heatwide', 'entropy') - X('heatnone', 'entropy'); holm_stats['heatwide_minus_heatnone_L'] = X('heatwide', 'living') - X('heatnone', 'living')
    holm_stats['wide_minus_pooled_E'] = X('wide', 'entropy') - X('pooled', 'entropy'); holm_stats['wide_minus_pooled_L'] = X('wide', 'living') - X('pooled', 'living')
    other = {}
    for arm in ARMS[1:]:
        for k in ('lineages', 'births', 'meltdowns', 'reinjected', 'energy', 'heat'): other[arm + '_' + k] = X(arm, k) - X('natural', k)
        other[arm + '_extinct'] = (X(arm, 'living') == 0).astype(float) - (X('natural', 'living') == 0).astype(float)
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for arm in ('fast', 'slow'):
        c = out['contrasts']; c[arm + '_L']['inside_pm5'] = bool(c[arm + '_L']['ci'][0] > -5 and c[arm + '_L']['ci'][1] < 5); c[arm + '_E']['inside_pm015'] = bool(c[arm + '_E']['ci'][0] > -.15 and c[arm + '_E']['ci'][1] < .15)
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, k, t).mean()) for k in ('living', 'lineages', 'entropy', 'births', 'meltdowns', 'reinjected', 'energy', 'heat', 'vault', 'pool')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['flow'] = {k: float(np.mean([r['arms'][arm]['flow'][k] for r in rows])) for k in ('salvaged', 'released', 'dispersed', 'reconstituted', 'meltdown_deaths')}
        out['arm_means'][arm]['extinct_by_240'] = int((X(arm, 'living') == 0).sum())
        out['arm_means'][arm]['dispersal'] = {k: float(D(arm, k).mean()) for k in ('reinjections', 'hosts_per100', 'zones_per100', 'median_dwell')}
    out['holm'] = holm({k: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
