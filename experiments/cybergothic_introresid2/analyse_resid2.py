"""Analysis for INTRON-RESID-2 (see REGISTRATION.md).  P_k = survival(intact, k) - survival(ruptured, k), percentage points.
Holm step-down at 0.05 over three, two-sided:  S1 = P_CONLY;  S2 = P_CONLY - P_ZONLY;  S3 = P_CONLY - P_AONLY.
Secondary: P_D, P_ZONLY, P_AONLY, P_ALL, P_CONLY - P_D, births ruptured-minus-intact, arm totals.  20,000 seed-cluster resamples, label intron-resid-2-v1."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
KEYS = ('D', 'CONLY', 'ZONLY', 'AONLY', 'ALL')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-resid-2-v1'); a = ap.parse_args()
    rows = [r for r in json.loads(lzma.decompress(open(a.results, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    Bt = {k: np.array([r['arms'][k]['births'] for r in rows], float) for k in rows[0]['arms']}
    P = {k: S[f'intact_{k}'] - S[f'ruptured_{k}'] for k in KEYS}
    stats = {'S1_P_CONLY': P['CONLY'], 'S2_P_CONLY_minus_P_ZONLY': P['CONLY'] - P['ZONLY'], 'S3_P_CONLY_minus_P_AONLY': P['CONLY'] - P['AONLY'],
             'P_D': P['D'], 'P_ZONLY': P['ZONLY'], 'P_AONLY': P['AONLY'], 'P_ALL': P['ALL'], 'CONLY_minus_D': P['CONLY'] - P['D']}
    births = {f'births_ruptured_minus_intact_{k}': Bt[f'ruptured_{k}'] - Bt[f'intact_{k}'] for k in KEYS}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, births={}, arm_totals={})
    def ci(v, scale):
        d = np.array([scale * v[i].mean() for i in idxs])
        return dict(estimate=float(scale * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                    p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k, v in stats.items(): out['contrasts'][k] = ci(v, 100)
    for k, v in births.items(): out['births'][k] = ci(v, 1)
    for k in S:
        ex, su = {}, {}
        for r in rows:
            for o, c in r['arms'][k]['executed'].items(): ex[o] = ex.get(o, 0) + c
            for o, c in r['arms'][k]['suppressed'].items(): su[o] = su.get(o, 0) + c
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), births=int(Bt[k].sum()), meltdown_deaths=int(sum(r['arms'][k]['meltdown'] for r in rows)),
                                   executed=dict(sorted(ex.items())), suppressed=dict(sorted(su.items())))
    out['holm'] = holm({'S1': out['contrasts']['S1_P_CONLY']['p'], 'S2': out['contrasts']['S2_P_CONLY_minus_P_ZONLY']['p'], 'S3': out['contrasts']['S3_P_CONLY_minus_P_AONLY']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
