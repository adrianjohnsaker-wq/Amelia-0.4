"""Analysis for INTRON-MECH-4 (see REGISTRATION.md).  numpy only.   usage: analyse_mech4.py HYBRID_RESULTS CANONICAL_RESULTS [--out FILE]
P_k = survival(natural graft) - survival(forced-active graft) with the founder's dangerous operations suppressed, percentage points, at 48 time units; k = D (forecast failure lethal), DNK (non-lethal).
Claims, per topology (two-sided, Holm step-down at 0.05 over four; 20,000 seed-cluster resamples, label intron-mech-4-v1:<topology>):
  N1 = P_D            the residual protection under D, re-measured on new seeds
  N2 = P_D - P_DNK    lethality of a failed forecast carries part of that residual
Secondary, untested: P_DNK; survival, meltdowns, forecasts, failures (lethal and non-lethal), failed-forecast deaths, prophecy executed by arm."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000


def one(path, label):
    rows = [r for r in json.loads(lzma.decompress(open(path, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    P = {k: S[f'natural_{k}'] - S[f'active_{k}'] for k in ('D', 'DNK')}
    stats = {'N1_P_D': P['D'], 'N2_P_D_minus_P_DNK': P['D'] - P['DNK'], 'P_DNK': P['DNK']}
    rng = rng_for('intron-mech-4-v1:' + label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, arm_totals={})
    for k, v in stats.items():
        d = np.array([100 * v[i].mean() for i in idxs])
        out['contrasts'][k] = dict(estimate=float(100 * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k in S:
        a = [r['arms'][k] for r in rows]
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), meltdown_deaths=int(sum(x['meltdown'] for x in a)), forecasts=int(sum(x['forecasts'] for x in a)),
                                    forecast_failures=int(sum(x['forecast_failures'] for x in a)), nonlethal_failures=int(sum(x['nonlethal_failures'] for x in a)),
                                    failed_prophecy_deaths=int(sum(1 for x in a if x['death_cause'] == 'failed_prophecy')),
                                    prophecy_executed=int(sum(x['executed'].get('prophecy', 0) for x in a)))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('hybrid'); ap.add_argument('canonical'); ap.add_argument('--out')
    a = ap.parse_args()
    out = {'hybrid': one(a.hybrid, 'hybrid'), 'canonical': one(a.canonical, 'canonical')}
    ps = {}
    for t in ('hybrid', 'canonical'):
        for k in ('N1_P_D', 'N2_P_D_minus_P_DNK'): ps[f'{k}_{t}'] = out[t]['contrasts'][k]['p']
    out['holm'] = holm(ps)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
