"""Analysis for INTRON-MECH-5 (see REGISTRATION.md).  numpy only.   usage: analyse_mech5.py HYBRID_RESULTS CANONICAL_RESULTS [--out FILE]
Survival of the founder at 48 time units after dispatch, percentage points; 20,000 seed-cluster resamples per topology, label intron-mech-5-v1:<topology>.
Holm step-down at 0.05 over four, two-sided (two claims in each topology):
  Q1 = survival(active graft, prophecy capped at n) - survival(active graft, uncapped)    matching the prophecy count rescues the forced-active founder
  Q2 = P_D = survival(natural) - survival(active), dangerous three suppressed              the residual protection, re-measured
Interval claim (no p-value; met if the 95% interval lies inside (-1.5, +1.5) points):
  Q3 = survival(natural) - survival(active graft, prophecy capped)                         no gap remains at matched prophecy count
Secondary: survival, forecasts, failures, failed-forecast deaths, prophecy executed by arm; populations in which the cap bound; populations with n = 0."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; MARGIN = 1.5


def one(path, label):
    rows = [r for r in json.loads(lzma.decompress(open(path, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    stats = {'Q1_active_capped_minus_uncapped': S['active_PCAP'] - S['active_D'], 'Q2_P_D': S['natural_D'] - S['active_D'],
             'Q3_natural_minus_active_capped': S['natural_D'] - S['active_PCAP']}
    rng = rng_for('intron-mech-5-v1:' + label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, arm_totals={})
    for k, v in stats.items():
        d = np.array([100 * v[i].mean() for i in idxs])
        out['contrasts'][k] = dict(estimate=float(100 * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    lo, hi = out['contrasts']['Q3_natural_minus_active_capped']['ci']; out['contrasts']['Q3_natural_minus_active_capped']['met_within_margin'] = bool(lo > -MARGIN and hi < MARGIN)
    px = lambda r, k: r['arms'][k]['executed'].get('prophecy', 0)
    out['cap_bound_populations'] = int(sum(1 for r in rows if px(r, 'active_D') > r['arms']['natural_D']['prophecy_executed']))
    out['natural_zero_prophecy_populations'] = int(sum(1 for r in rows if r['arms']['natural_D']['prophecy_executed'] == 0))
    for k in S:
        a = [r['arms'][k] for r in rows]
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), forecasts=int(sum(x['forecasts'] for x in a)), forecast_failures=int(sum(x['forecast_failures'] for x in a)),
                                    failed_prophecy_deaths=int(sum(1 for x in a if x['death_cause'] == 'failed_prophecy')), prophecy_executed=int(sum(x['executed'].get('prophecy', 0) for x in a)))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('hybrid'); ap.add_argument('canonical'); ap.add_argument('--out')
    a = ap.parse_args()
    out = {'hybrid': one(a.hybrid, 'hybrid'), 'canonical': one(a.canonical, 'canonical')}
    ps = {f'{k}_{t}': out[t]['contrasts'][k]['p'] for t in ('hybrid', 'canonical') for k in ('Q1_active_capped_minus_uncapped', 'Q2_P_D')}
    out['holm'] = holm(ps)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
