"""Analysis for INTRON-SEL-1 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling of seeds shared by all contrasts); label intron-sel-1-v1.
Holm step-down at 0.05 over four, two-sided:
  S1 = living(silent) - living(active) at 240 time units      does the silent tail raise the population at the long horizon
  S2 = the same at 120 time units
  S3 = births(silent) - births(active) at 240                 does silence cost births at population scale
  S4 = living(silent) - living(bare) at 240                   does a silent tail beat carrying no extra code
Secondary, untested: the same contrasts on the second body (silent2, active2); living at 60 and 180; closed-intron carriers, lineages, founder descendants alive,
meltdown and failed-prophecy deaths at 240 by arm; extinction counts."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
ARMS = ('silent', 'active', 'bare', 'silent2', 'active2')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-sel-1-v1'); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, t, k: np.array([r['arms'][arm][t][k] for r in rows], float)
    stats = {'S1_living_240_silent_minus_active': X('silent', '240', 'living') - X('active', '240', 'living'),
             'S2_living_120_silent_minus_active': X('silent', '120', 'living') - X('active', '120', 'living'),
             'S3_births_240_silent_minus_active': X('silent', '240', 'births') - X('active', '240', 'births'),
             'S4_living_240_silent_minus_bare': X('silent', '240', 'living') - X('bare', '240', 'living'),
             'living_240_silent2_minus_active2': X('silent2', '240', 'living') - X('active2', '240', 'living'),
             'living_120_silent2_minus_active2': X('silent2', '120', 'living') - X('active2', '120', 'living'),
             'living_240_active_minus_bare': X('active', '240', 'living') - X('bare', '240', 'living'),
             'living_60_silent_minus_active': X('silent', '60', 'living') - X('active', '60', 'living'),
             'living_180_silent_minus_active': X('silent', '180', 'living') - X('active', '180', 'living'),
             'carriers_240_silent_minus_active': X('silent', '240', 'carriers') - X('active', '240', 'carriers'),
             'founder_descendants_240_silent_minus_active': X('silent', '240', 'founder_descendants_alive') - X('active', '240', 'founder_descendants_alive'),
             'meltdowns_240_silent_minus_active': X('silent', '240', 'meltdowns') - X('active', '240', 'meltdowns'),
             'failed_prophecy_240_silent_minus_active': X('silent', '240', 'failed_prophecy') - X('active', '240', 'failed_prophecy')}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in stats.items():
        d = np.array([v[i].mean() for i in idxs])
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, t, k).mean()) for k in ('living', 'carriers', 'births', 'lineages', 'founder_descendants_alive', 'meltdowns', 'failed_prophecy')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['extinct_by_240'] = int((X(arm, '240', 'living') == 0).sum())
    out['holm'] = holm({k.split('_')[0]: out['contrasts'][k]['p'] for k in list(stats)[:4]})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
