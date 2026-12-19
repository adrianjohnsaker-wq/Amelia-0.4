"""Analysis for INTRON-RESID-6 (see REGISTRATION.md).  numpy only.  usage: analyse_resid6.py RESULTS [--out FILE]   (canonical-topology results)
P_k = survival(intact, set k) - survival(ruptured, set k), percentage points; sets N (none), D (dangerous opcodes), DC (D + Chrono), PROPH (only prophecy allowed).
Holm step-down at 0.05 over four, two-sided, 20,000 population resamples, label intron-resid-6-v1:
  C1  P_N              the stop codon protects in the canonical Numogram (INTRON-RESID-1 / R6 re-measured there)
  C2  P_D              a residual protection remains once the dangerous three are suppressed
  C3  P_D - P_DC       the Chrono operations carry part of that residual (necessity)
  C4  P_PROPH          prophecy alone gives protection (sufficiency)
Secondary, untested: P_DC; births ruptured minus intact; operations executed, forecasts, forecast failures and meltdown deaths by arm."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
KEYS = ('N', 'D', 'DC', 'PROPH')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-resid-6-v1'); a = ap.parse_args()
    rows = [r for r in json.loads(lzma.decompress(open(a.results, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    Bt = {k: np.array([r['arms'][k]['births'] for r in rows], float) for k in rows[0]['arms']}
    P = {k: S[f'intact_{k}'] - S[f'ruptured_{k}'] for k in KEYS}
    stats = {'C1_P_N': P['N'], 'C2_P_D': P['D'], 'C3_P_D_minus_P_DC': P['D'] - P['DC'], 'C4_P_PROPH': P['PROPH'], 'P_DC': P['DC']}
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
                                   forecasts=int(sum(r['arms'][k]['forecasts'] for r in rows)), forecast_failures=int(sum(r['arms'][k]['forecast_failures'] for r in rows)),
                                   executed=dict(sorted(ex.items())), suppressed=dict(sorted(su.items())))
    out['holm'] = holm({'C1': out['contrasts']['C1_P_N']['p'], 'C2': out['contrasts']['C2_P_D']['p'], 'C3': out['contrasts']['C3_P_D_minus_P_DC']['p'], 'C4': out['contrasts']['C4_P_PROPH']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
