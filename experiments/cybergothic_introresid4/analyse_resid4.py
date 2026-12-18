"""Analysis for INTRON-RESID-4 (see REGISTRATION.md).  Percentage points of survival at 24 time units; 20,000 seed-cluster resamples; label intron-resid-4-v1.
Holm step-down at 0.05 over two, two-sided:
  C1 = survival(ruptured, capped) - survival(ruptured, uncapped)    does matching the count rescue the ruptured recipient
  C2 = survival(intact) - survival(ruptured, capped)                does a gap remain at matched count
Secondary: P_CONLY (intact minus ruptured uncapped), share of P_CONLY removed by the cap (point ratio), P_ALL, births, counts of Chrono operations by arm, populations in which the cap bound."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
CHRONO = ('freeze', 'replay', 'prophecy', 'delay', 'recall')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-resid-4-v1'); a = ap.parse_args()
    rows = [r for r in json.loads(lzma.decompress(open(a.results, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] for r in rows], float) for k in rows[0]['arms']}
    Bt = {k: np.array([r['arms'][k]['births'] for r in rows], float) for k in rows[0]['arms']}
    stats = {'C1_ruptured_capped_minus_uncapped': S['ruptured_CAP'] - S['ruptured_CONLY'], 'C2_intact_minus_ruptured_capped': S['intact_CONLY'] - S['ruptured_CAP'],
             'P_CONLY': S['intact_CONLY'] - S['ruptured_CONLY'], 'P_ALL': S['intact_ALL'] - S['ruptured_ALL']}
    births = {'births_ruptured_capped_minus_intact': Bt['ruptured_CAP'] - Bt['intact_CONLY'], 'births_ruptured_uncapped_minus_intact': Bt['ruptured_CONLY'] - Bt['intact_CONLY']}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, births={}, arm_totals={})
    def ci(v, scale):
        d = np.array([scale * v[i].mean() for i in idxs])
        return dict(estimate=float(scale * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                    p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k, v in stats.items(): out['contrasts'][k] = ci(v, 100)
    for k, v in births.items(): out['births'][k] = ci(v, 1)
    pc = out['contrasts']['P_CONLY']['estimate']; c1 = out['contrasts']['C1_ruptured_capped_minus_uncapped']['estimate']
    out['share_of_P_CONLY_removed_by_cap'] = float(c1 / pc) if pc else None
    cn = lambda r, k: sum(r['arms'][k]['executed'].get(o, 0) for o in CHRONO)
    out['cap_bound_populations'] = int(sum(1 for r in rows if cn(r, 'ruptured_CONLY') > r['arms']['intact_CONLY']['chrono_executed']))
    out['chrono_executed'] = {k: int(sum(cn(r, k) for r in rows)) for k in ('intact_CONLY', 'ruptured_CONLY', 'ruptured_CAP')}
    out['intact_zero_chrono_populations'] = int(sum(1 for r in rows if r['arms']['intact_CONLY']['chrono_executed'] == 0))
    for k in S:
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), births=int(Bt[k].sum()), meltdown_deaths=int(sum(r['arms'][k]['meltdown'] for r in rows)))
    out['holm'] = holm({'C1': out['contrasts']['C1_ruptured_capped_minus_uncapped']['p'], 'C2': out['contrasts']['C2_intact_minus_ruptured_capped']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
