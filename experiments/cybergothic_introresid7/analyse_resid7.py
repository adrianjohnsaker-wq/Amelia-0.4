"""Analysis for INTRON-RESID-7 (see REGISTRATION.md).  Percentage points of survival at 24 time units; 20,000 seed-cluster resamples (one resampling of the eligible
seeds shared by all contrasts); label intron-resid-7-v1.
Holm step-down at 0.05 over two, two-sided:
  K1 = (intact - ruptured, standard)  minus  (intact - ruptured, forecasts nonlethal)        does removing the lethality remove part of the gap
  K2 = survival(ruptured, prophecy capped at the intact count) - survival(ruptured, uncapped)  does matching the prophecy count rescue the ruptured recipient
Interval claims (no p-value; met if the 95% interval lies inside (-1.5, +1.5) points):
  K3 = survival(intact) - survival(ruptured, prophecy capped)                                  no gap remains at matched prophecy count
  K4 = survival(ruptured, 09->90) - survival(ruptured, 09->00), on populations in which the 09->90 edit opens the transferred digits
Secondary: P_CONLY, G_NOKILL, share of P_CONLY removed by NOKILL and by PCAP (point ratios), within-stop NOKILL effects, births, forecasts, forecast failures and
failed-prophecy deaths by arm, prophecy operations executed, populations in which the cap bound, ALT subset size."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
MARGIN = 1.5


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-resid-7-v1'); a = ap.parse_args()
    rows = [r for r in json.loads(lzma.decompress(open(a.results, 'rb').read())) if r['eligible']]
    n = len(rows)
    S = {k: np.array([r['arms'][k]['survived'] if k in r['arms'] else 0 for r in rows], float) for k in ('intact_CONLY', 'ruptured_CONLY', 'intact_NOKILL', 'ruptured_NOKILL', 'ruptured_PCAP', 'ruptured_ALT')}
    Bt = {k: np.array([r['arms'][k]['births'] if k in r['arms'] else 0 for r in rows], float) for k in S}
    alt = np.array([1.0 if 'ruptured_ALT' in r['arms'] else 0.0 for r in rows])
    P = S['intact_CONLY'] - S['ruptured_CONLY']; GNK = S['intact_NOKILL'] - S['ruptured_NOKILL']
    stats = {'K1_gap_standard_minus_gap_nonlethal': P - GNK, 'K2_ruptured_pcap_minus_uncapped': S['ruptured_PCAP'] - S['ruptured_CONLY'],
             'K3_intact_minus_ruptured_pcap': S['intact_CONLY'] - S['ruptured_PCAP'],
             'P_CONLY': P, 'G_NOKILL': GNK,
             'intact_nokill_minus_intact': S['intact_NOKILL'] - S['intact_CONLY'], 'ruptured_nokill_minus_ruptured': S['ruptured_NOKILL'] - S['ruptured_CONLY']}
    births = {'births_ruptured_pcap_minus_intact': Bt['ruptured_PCAP'] - Bt['intact_CONLY'], 'births_ruptured_nokill_minus_intact_nokill': Bt['ruptured_NOKILL'] - Bt['intact_NOKILL'],
              'births_ruptured_minus_intact': Bt['ruptured_CONLY'] - Bt['intact_CONLY']}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, alt_populations=int(alt.sum()), contrasts={}, births={}, arm_totals={})
    def ci(v, scale):
        d = np.array([scale * v[i].mean() for i in idxs])
        return dict(estimate=float(scale * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                    p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for k, v in stats.items(): out['contrasts'][k] = ci(v, 100)
    for k, v in births.items(): out['births'][k] = ci(v, 1)
    v4 = (S['ruptured_ALT'] - S['ruptured_CONLY']) * alt
    d4 = np.array([100 * v4[i].sum() / alt[i].sum() for i in idxs])
    out['contrasts']['K4_ruptured_alt_minus_standard_on_alt_populations'] = dict(
        estimate=float(100 * v4.sum() / alt.sum()), ci=[float(np.percentile(d4, 2.5)), float(np.percentile(d4, 97.5))], p=None)
    v5 = (S['intact_CONLY'] - S['ruptured_ALT']) * alt
    d5 = np.array([100 * v5[i].sum() / alt[i].sum() for i in idxs])
    out['contrasts']['intact_minus_ruptured_alt_on_alt_populations'] = dict(
        estimate=float(100 * v5.sum() / alt.sum()), ci=[float(np.percentile(d5, 2.5)), float(np.percentile(d5, 97.5))], p=None)
    for k in ('K3_intact_minus_ruptured_pcap', 'K4_ruptured_alt_minus_standard_on_alt_populations'):
        lo, hi = out['contrasts'][k]['ci']; out['contrasts'][k]['met_within_margin'] = bool(lo > -MARGIN and hi < MARGIN)
    pc = out['contrasts']['P_CONLY']['estimate']
    out['share_of_P_CONLY_removed_by_nokill'] = float(out['contrasts']['K1_gap_standard_minus_gap_nonlethal']['estimate'] / pc) if pc else None
    out['share_of_P_CONLY_removed_by_pcap'] = float(out['contrasts']['K2_ruptured_pcap_minus_uncapped']['estimate'] / pc) if pc else None
    px = lambda r, k: r['arms'][k]['executed'].get('prophecy', 0)
    out['cap_bound_populations'] = int(sum(1 for r in rows if px(r, 'ruptured_CONLY') > r['arms']['intact_CONLY']['prophecy_executed']))
    out['intact_zero_prophecy_populations'] = int(sum(1 for r in rows if r['arms']['intact_CONLY']['prophecy_executed'] == 0))
    for k in S:
        rs = [r['arms'][k] for r in rows if k in r['arms']]
        out['arm_totals'][k] = dict(populations=len(rs), survived=int(sum(x['survived'] for x in rs)), births=int(sum(x['births'] for x in rs)),
                                    meltdown_deaths=int(sum(x['meltdown'] for x in rs)), forecasts=int(sum(x['forecasts'] for x in rs)),
                                    forecast_failures=int(sum(x['forecast_failures'] for x in rs)), failed_prophecy_deaths=int(sum(x['failed_prophecy_deaths'] for x in rs)),
                                    prophecy_executed=int(sum(x['executed'].get('prophecy', 0) for x in rs)))
    out['holm'] = holm({'K1': out['contrasts']['K1_gap_standard_minus_gap_nonlethal']['p'], 'K2': out['contrasts']['K2_ruptured_pcap_minus_uncapped']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
