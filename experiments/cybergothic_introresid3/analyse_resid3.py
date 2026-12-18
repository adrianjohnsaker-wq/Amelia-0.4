"""Analysis for INTRON-RESID-3 (see REGISTRATION.md).  P_k = survival(intact, k) - survival(ruptured, k), percentage points; 20,000 seed-cluster resamples; label intron-resid-3-v1.
Holm step-down at 0.05 over five, two-sided:  L_k = P_CONLY - P_NOk for k in freeze, replay, prophecy, delay, recall (what removing one Chrono operation from the family does to the protection).
Secondary: P_CONLY, P for each single-operation arm and each NO arm, births ruptured-minus-intact, executed operation counts by arm."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
OPS = ('FREEZE', 'REPLAY', 'PROPH', 'DELAY', 'RECALL')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-resid-3-v1'); a = ap.parse_args()
    rows = [r for r in json.loads(lzma.decompress(open(a.results, 'rb').read())) if r['eligible']]
    n = len(rows)
    keys = ('CONLY',) + OPS + tuple('NO' + k for k in OPS)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    Bt = {k: np.array([r['arms'][k]['births'] for r in rows], float) for k in rows[0]['arms']}
    P = {k: S[f'intact_{k}'] - S[f'ruptured_{k}'] for k in keys}
    stats = {f'L_{k}': P['CONLY'] - P['NO' + k] for k in OPS}
    stats.update({'P_CONLY': P['CONLY']}); stats.update({f'P_{k}': P[k] for k in OPS}); stats.update({f'P_NO{k}': P['NO' + k] for k in OPS})
    births = {f'births_ruptured_minus_intact_{k}': Bt[f'ruptured_{k}'] - Bt[f'intact_{k}'] for k in keys}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, births={}, arm_totals={})
    def ci(v, scale):
        d = np.array([scale * v[i].mean() for i in idxs])
        return dict(estimate=float(scale * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                    p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k, v in stats.items(): out['contrasts'][k] = ci(v, 100)
    for k, v in births.items(): out['births'][k] = ci(v, 1)
    for k in S:
        ex = {}
        for r in rows:
            for o, c in r['arms'][k]['executed'].items(): ex[o] = ex.get(o, 0) + c
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), births=int(Bt[k].sum()), meltdown_deaths=int(sum(r['arms'][k]['meltdown'] for r in rows)), executed=dict(sorted(ex.items())))
    out['holm'] = holm({k: out['contrasts'][f'L_{k}']['p'] for k in OPS})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
