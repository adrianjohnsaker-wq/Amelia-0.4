"""Analysis for INTRON-CLOSE-1 (see REGISTRATION.md).  numpy only.  usage: analyse_close.py HYBRID_RESULTS CANONICAL_RESULTS [--out FILE]
Survival of the recipient at 24 time units, percentage points; 20,000 seed-cluster resamples per topology (one resampling of the eligible seeds shared by all contrasts), label intron-close-1-v1:<topology>.
gap_k = survival(intact, k) - survival(ruptured, k) for k in N (free-running host), NK (failed forecast non-fatal), D (dangerous three suppressed), DNK (both).
Holm step-down at 0.05 over six, two-sided (three claims in each topology):
  G1 = gap_N - gap_NK                          lethality of a failed forecast carries part of the free-running gap
  G2 = gap_N - gap_D                           the dangerous operations carry part of it
  G3 = survival(ruptured, N, prophecy capped at the intact count) - survival(ruptured, N)     the prophecy count carries part of it
Interval claim (no p-value; met if the 95% interval lies inside (-1.5, +1.5) points), per topology:
  G4 = gap_DNK                                 the chain closes: with the dangerous three suppressed and failure non-fatal, no gap remains in a host that runs every other operation
Secondary (intervals, untested): the accounting of gap_N and gap_D by cause of death (meltdown, failed forecast, other: ruptured minus intact deaths, the three summing to the gap); gap_N, gap_NK, gap_D, gap_DNK; the share of gap_N left unexplained, gap_DNK / gap_N; the interaction gap_N - gap_D - gap_NK + gap_DNK; gap_CAPD = intact_D - capped ruptured_D;
births by arm; deaths by cause by arm; forecasts, failures, prophecy executed; populations in which each cap bound."""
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
    gap = {k: S['intact_' + k] - S['ruptured_' + k] for k in ('N', 'NK', 'D', 'DNK')}
    stats = {'G1_gap_N_minus_gap_NK': gap['N'] - gap['NK'], 'G2_gap_N_minus_gap_D': gap['N'] - gap['D'], 'G3_ruptured_capN_minus_N': S['ruptured_CAPN'] - S['ruptured_N'],
             'G4_gap_DNK': gap['DNK'], 'gap_N': gap['N'], 'gap_NK': gap['NK'], 'gap_D': gap['D'],
             'interaction_N_minus_D_minus_NK_plus_DNK': gap['N'] - gap['D'] - gap['NK'] + gap['DNK'],
             'gap_CAPD_intact_D_minus_capped_ruptured_D': S['intact_D'] - S['ruptured_CAPD'], 'gap_CAPN_intact_N_minus_capped_ruptured_N': S['intact_N'] - S['ruptured_CAPN'],
             'G3b_ruptured_capD_minus_D': S['ruptured_CAPD'] - S['ruptured_D']}
    M = {k: np.array([r['arms'][k]['meltdown'] for r in rows], float) for k in S}
    F = {k: np.array([1.0 if r['arms'][k]['failed_prophecy_deaths'] else 0.0 for r in rows], float) for k in S}
    for k in ('N', 'D'):
        stats[f'account_{k}_meltdown_deaths_ruptured_minus_intact'] = M['ruptured_' + k] - M['intact_' + k]
        stats[f'account_{k}_failed_prophecy_deaths_ruptured_minus_intact'] = F['ruptured_' + k] - F['intact_' + k]
        stats[f'account_{k}_other_deaths_ruptured_minus_intact'] = gap[k] - (M['ruptured_' + k] - M['intact_' + k]) - (F['ruptured_' + k] - F['intact_' + k])
    rng = rng_for('intron-close-1-v1:' + label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(eligible=n, contrasts={}, arm_totals={})
    for k, v in stats.items():
        d = np.array([100 * v[i].mean() for i in idxs])
        out['contrasts'][k] = dict(estimate=float(100 * v.mean()), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    lo, hi = out['contrasts']['G4_gap_DNK']['ci']; out['contrasts']['G4_gap_DNK']['met_within_margin'] = bool(lo > -MARGIN and hi < MARGIN)
    # unexplained share gap_DNK / gap_N : ratio of means, bootstrap
    ratio = lambda i: gap['DNK'][i].mean() / gap['N'][i].mean() if gap['N'][i].mean() else float('nan')
    rs = np.array([ratio(i) for i in idxs])
    out['unexplained_share_gap_DNK_over_gap_N'] = dict(estimate=float(gap['DNK'].mean() / gap['N'].mean()) if gap['N'].mean() else None,
                                                       ci=[float(np.nanpercentile(rs, 2.5)), float(np.nanpercentile(rs, 97.5))])
    px = lambda r, k: r['arms'][k]['executed'].get('prophecy', 0)
    out['cap_bound_populations'] = dict(CAPN=int(sum(1 for r in rows if px(r, 'ruptured_N') > r['arms']['intact_N']['prophecy_executed'])),
                                        CAPD=int(sum(1 for r in rows if px(r, 'ruptured_D') > r['arms']['intact_D']['prophecy_executed'])))
    for k in S:
        a = [r['arms'][k] for r in rows]
        out['arm_totals'][k] = dict(survived=int(S[k].sum()), births=int(sum(x['births'] for x in a)), meltdown_deaths=int(sum(x['meltdown'] for x in a)),
                                    forecasts=int(sum(x['forecasts'] for x in a)), forecast_failures=int(sum(x['forecast_failures'] for x in a)),
                                    failed_prophecy_deaths=int(sum(x['failed_prophecy_deaths'] for x in a)), prophecy_executed=int(sum(x['executed'].get('prophecy', 0) for x in a)))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('hybrid'); ap.add_argument('canonical'); ap.add_argument('--out'); a = ap.parse_args()
    out = {'hybrid': one(a.hybrid, 'hybrid'), 'canonical': one(a.canonical, 'canonical')}
    ps = {f'{k}_{t}': out[t]['contrasts'][k]['p'] for t in ('hybrid', 'canonical') for k in ('G1_gap_N_minus_gap_NK', 'G2_gap_N_minus_gap_D', 'G3_ruptured_capN_minus_N')}
    out['holm'] = holm(ps)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
