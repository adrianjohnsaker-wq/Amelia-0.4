"""Analysis for INTRON-SEL-2 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling of seeds shared by all contrasts); label intron-sel-2-v1.
Holm step-down at 0.05 over four, two-sided, all at 240 time units, living hosts:
  B1 = silent_barred - active_barred         the silenced-actions route alone (insertions into introns barred in both arms)
  B2 = silent - silent_barred                what the insertion route adds to the silent tail
  B3 = (silent - active) - (silent_barred - active_barred)   the share of INTRON-SEL-1's gap that depends on insertions
  B4 = active_barred - active                a control: the effect of the bar where the tail is not a closed intron
Interval claims (not Holm-tested): B3 and B2 are 'small' if the 95% interval lies inside +-5 hosts.
Secondary, untested: the same at 120 units; births, carriers, meltdowns, failed-prophecy deaths at 240 by arm."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
ARMS = ('silent', 'silent_barred', 'active', 'active_barred')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-sel-2-v1'); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, t, k: np.array([r['arms'][arm][t][k] for r in rows], float)
    L = lambda arm, t='240': X(arm, t, 'living')
    stats = {'B1_barred_gap_240': L('silent_barred') - L('active_barred'),
             'B2_insertion_route_240': L('silent') - L('silent_barred'),
             'B3_gap_difference_240': (L('silent') - L('active')) - (L('silent_barred') - L('active_barred')),
             'B4_bar_in_active_240': L('active_barred') - L('active'),
             'unbarred_gap_240': L('silent') - L('active'),
             'barred_gap_120': L('silent_barred', '120') - L('active_barred', '120'),
             'unbarred_gap_120': L('silent', '120') - L('active', '120'),
             'bar_in_silent_120': L('silent', '120') - L('silent_barred', '120'),
             'births_barred_gap_240': X('silent_barred', '240', 'births') - X('active_barred', '240', 'births'),
             'carriers_barred_gap_240': X('silent_barred', '240', 'carriers') - X('active_barred', '240', 'carriers'),
             'meltdowns_barred_gap_240': X('silent_barred', '240', 'meltdowns') - X('active_barred', '240', 'meltdowns'),
             'failed_prophecy_barred_gap_240': X('silent_barred', '240', 'failed_prophecy') - X('active_barred', '240', 'failed_prophecy')}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in stats.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], inside_pm5=bool(lo > -5 and hi < 5),
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, t, k).mean()) for k in ('living', 'carriers', 'births', 'lineages', 'meltdowns', 'failed_prophecy')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['extinct_by_240'] = int((L(arm) == 0).sum())
    out['holm'] = holm({k.split('_')[0]: out['contrasts'][k]['p'] for k in list(stats)[:4]})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
