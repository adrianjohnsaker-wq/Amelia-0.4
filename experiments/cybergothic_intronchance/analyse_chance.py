"""Analysis for INTRON-CHANCE-1 (see REGISTRATION.md).  numpy only.
Co-primary (two-sided, Holm at 0.05 over two):
  A  mean over populations of [created intron events - expected under uniform single-digit mutation], parser mode 'self'
  B  mean over populations (both modes with living hosts) of [fraction of living hosts carrying >= 1 intron at the horizon, 'self' minus 'literal']
"""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B_RES = 20000


def pval(d):
    return float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (len(d) + 1)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-chance-1-v1')
    a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    g = lambda mode, key: np.array([r['modes'][mode][key] for r in rows], float)
    excess = {m: g(m, 'created_events') - g(m, 'expected_created_uniform') for m in ('self', 'literal', 'intron_active', 'promoter_open')}
    live_s, live_l = g('self', 'final_living'), g('literal', 'final_living')
    fr_s = np.where(live_s > 0, g('self', 'hosts_with_intron') / np.maximum(live_s, 1), np.nan)
    fr_l = np.where(live_l > 0, g('literal', 'hosts_with_intron') / np.maximum(live_l, 1), np.nan)
    ok = ~np.isnan(fr_s) & ~np.isnan(fr_l)
    diff = fr_s - fr_l
    rng = rng_for(a.label)
    bA = np.empty(B_RES); bB = np.empty(B_RES); bL = np.empty(B_RES)
    idxs = [rng.integers(0, n, n) for _ in range(B_RES)]
    for b, idx in enumerate(idxs):
        bA[b] = excess['self'][idx].mean(); bL[b] = excess['literal'][idx].mean()
        o = ok[idx]; bB[b] = diff[idx][o].mean() if o.any() else np.nan
    bB = bB[~np.isnan(bB)]
    out = dict(populations=n, seeds=[rows[0]['seed'], rows[-1]['seed']], both_modes_living=int(ok.sum()))
    def pack(est, d): return dict(estimate=float(est), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], p=pval(d))
    out['A_self_created_minus_expected'] = pack(excess['self'].mean(), bA)
    out['B_self_minus_literal_fraction_hosts_with_intron'] = pack(diff[ok].mean(), bB)
    out['S_literal_created_minus_expected'] = pack(excess['literal'].mean(), bL)
    out['holm'] = holm({'A': out['A_self_created_minus_expected']['p'], 'B': out['B_self_minus_literal_fraction_hosts_with_intron']['p']})
    desc = {}
    for m in ('self', 'literal', 'intron_active', 'promoter_open'):
        c = g(m, 'created_events'); e = g(m, 'expected_created_uniform')
        desc[m] = dict(mutations=int(g(m, 'single_digit_mutations').sum()), created_events=int(c.sum()), expected_created_uniform=float(e.sum()),
                       populations_with_created_intron=int((c > 0).sum()),
                       populations_expected_with_created_intron_approx=float((1 - np.exp(-e)).sum()),
                       mean_final_living=float(g(m, 'final_living').mean()), extinct=int(g(m, 'empty_at_horizon').sum()),
                       mean_final_intron_spans=float(g(m, 'final_intron_spans').mean()), mean_hosts_with_intron=float(g(m, 'hosts_with_intron').mean()))
    out['descriptive'] = desc
    out['initial_hosts_with_intron_fraction'] = float(sum(r['initial_hosts_with_intron'] for r in rows) / sum(r['initial_hosts'] for r in rows))
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
