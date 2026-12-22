"""INTRON-LOOP-1 analysis (see REGISTRATION.md).  One analysis per topology; seed-cluster bootstrap, 20,000 resamples shared by all statistics.
Switch at T=120, read at 240.  All quantities are logs of ratios of means over seeds.
  R_T     ln(hosts silent / hosts active) at T          R_off, R_keep   the same at 240, code off / kept, full size
  K       ln(silent / active) at 240 in off_match (equal numbers at T)          S = (R_off - R_T) - K      so R_off = R_T + K + S exactly
  Phi     ln(hosts at 240 / hosts after switch), both histories pooled, off_full minus the same for off_half
Holm step-down at 0.05 over five, two-sided:  C1 R_off;  C2 Phi;  C3 K;  C4 R_off - R_T;  C5 R_keep - R_off.
Margin ln 1.10 for 'no effect of practical size' (whole 95% interval inside): Phi, K, R_off - R_T."""
import argparse, json, lzma, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000; D = math.log(1.10)


def table(rows, T, end):
    out = {}
    for arm in rows[0]['switch'][T]:
        for h in ('silent', 'active'):
            for f in ('before', 'after', end):
                out[(arm, h, f)] = np.array([r['switch'][T][arm][h][f] for r in rows], float)
    return out


def stats(m, end):
    ln = np.log; e = lambda a, h: m[(a, h, end)]; n = lambda a, h: m[(a, h, 'after')]
    R = lambda a: ln(e(a, 'silent') / e(a, 'active'))
    g = lambda a: ln((e(a, 'silent') + e(a, 'active')) / (n(a, 'silent') + n(a, 'active')))
    s = {'R_T': ln(m[('off_full', 'silent', 'before')] / m[('off_full', 'active', 'before')]), 'R_off': R('off_full'), 'R_keep': R('keep_full'), 'K': R('off_match'),
         'Phi': g('off_full') - g('off_half'), 'Phi_quarter': g('off_full') - g('off_quarter'), 'Phi_keep': g('keep_full') - g('keep_half')}
    s['R_off-R_T'] = s['R_off'] - s['R_T']; s['S'] = s['R_off-R_T'] - s['K']; s['R_keep-R_off'] = s['R_keep'] - s['R_off']
    return s


def contrasts(tab, end, rng):
    n = len(next(iter(tab.values()))); idx = rng.integers(0, n, (B, n))
    est = stats({k: v.mean() for k, v in tab.items()}, end); dist = stats({k: v[idx].mean(axis=1) for k, v in tab.items()}, end)
    c = {}
    for k, d in dist.items():
        lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        c[k] = dict(estimate=float(est[k]), ci=[lo, hi], inside_margin=bool(lo > -D and hi < D), p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    return c


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', required=True); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read()))
    c = contrasts(table(rows, '120', '240'), '240', rng_for(a.label))
    h = holm({'C1': c['R_off']['p'], 'C2': c['Phi']['p'], 'C3': c['K']['p'], 'C4': c['R_off-R_T']['p'], 'C5': c['R_keep-R_off']['p']})
    out = dict(seeds=len(rows), label=a.label, margin=D, contrasts=c, holm=h,
               arm_means={arm: {hh: {f: float(np.mean([r['switch']['120'][arm][hh][f] for r in rows])) for f in ('before', 'after', '240')} for hh in ('silent', 'active')} for arm in rows[0]['switch']['120']},
               cap_refusals=sum(x[hh]['cap_refusals'] for r in rows for sw in r['switch'].values() for x in sw.values() for hh in ('silent', 'active')))
    sub = [r for r in rows if '60' in r['switch']]
    if sub:
        out['descriptive'] = {f'T{T}_at{end}': {'seeds': len(sub), 'contrasts': contrasts(table(sub, T, end), end, rng_for(f'{a.label}-T{T}-{end}'))}
                              for T, end in (('120', '360'), ('60', '180'), ('60', '300'))}
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)


if __name__ == '__main__': main()
