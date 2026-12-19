"""Analysis for INTRON-RET-1 (see REGISTRATION.md).  Population-cluster bootstrap, 20,000 resamples (one resampling shared by all contrasts); label intron-ret-1-v1.
B_t = mean over populations in which both modes have living hosts at t of (fraction of living hosts carrying a closed intron, self minus literal), percentage points.
Holm step-down at 0.05 over two, two-sided:  B120, B240.   Interval claims (not Holm-tested): B_t is 'small' if its 95% interval lies inside +-3 points.
Secondary, untested: B at 60 and 180; hosts with an intron, intron spans per living host, living hosts and births by mode and time; extinctions."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-ret-1-v1'); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); out = dict(populations=len(rows), contrasts={}, descriptive={})
    rng = rng_for(a.label); n = len(rows); idxs = [rng.integers(0, n, n) for _ in range(B)]
    def frac(mode, t, key='hosts_with_intron'):
        return np.array([r['modes'][mode][t][key] / r['modes'][mode][t]['living'] if r['modes'][mode][t]['living'] else np.nan for r in rows])
    for t in ('60', '120', '180', '240'):
        d = frac('self', t) - frac('literal', t); ok = ~np.isnan(d); v = np.where(ok, 100 * d, 0.); m = ok.astype(float)
        est = v.sum() / m.sum(); boots = np.array([v[i].sum() / m[i].sum() for i in idxs])
        lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
        out['contrasts'][f'B{t}'] = dict(estimate=float(est), ci=[lo, hi], both_living=int(m.sum()), inside_pm3=bool(lo > -3 and hi < 3),
                                         p=float(min(1., 2 * (min((boots <= 0).sum(), (boots >= 0).sum()) + 1) / (B + 1))))
    for mode in ('self', 'literal'):
        out['descriptive'][mode] = {t: {k: float(np.mean([r['modes'][mode][t][k] for r in rows])) for k in ('living', 'hosts_with_intron', 'intron_spans', 'births')} for t in ('60', '120', '180', '240')}
        out['descriptive'][mode]['extinct_by_240'] = int(sum(r['modes'][mode]['240']['living'] == 0 for r in rows))
    out['holm'] = holm({'B120': out['contrasts']['B120']['p'], 'B240': out['contrasts']['B240']['p']})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
