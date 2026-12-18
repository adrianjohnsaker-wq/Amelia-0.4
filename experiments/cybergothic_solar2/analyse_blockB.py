"""SOLAR-2 Block B (exploratory; written after the seal, not frozen).  usage: analyse_blockB.py results/solar2_blockB_*.json.xz [--out FILE]
For each setting (feedback gain or clock gain) and each of closed/open: survival at S = 1.0 and 1.4, and the mean over S in {2.0, 3.0} of meltdowns and flights per world.
Open-minus-closed contrasts with 95% intervals from 5,000 seed resamples (paired seeds).  No p-values, no Holm family."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for
B = 5000


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--out'); a = ap.parse_args()
    out = {}
    for f in sorted(a.files):
        rows = json.loads(lzma.decompress(open(f, 'rb').read()))
        g, fg = rows[0]['g'], rows[0]['feedback_gain']
        seeds = sorted({r['seed'] for r in rows}); n = len(seeds)
        def arr(arm, S, k): 
            v = {r['seed']: r[k] for r in rows if r['arm'] == arm and r['S'] == S}
            return np.array([float(v[s]) for s in seeds])
        res = dict(g=g, feedback_gain=fg, n_seeds=n)
        rng = rng_for(f'solar-2-blockB:{g}:{fg}'); idx = [rng.integers(0, n, n) for _ in range(B)]
        def contrast(fn):
            c, o = fn('closed'), fn('open'); d = np.array([o[i].mean() - c[i].mean() for i in idx])
            return dict(closed=float(c.mean()), open=float(o.mean()), open_minus_closed=float(o.mean() - c.mean()),
                        ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))])
        for S in (1.0, 1.4):
            res[f'survival_S{S}'] = contrast(lambda arm: arr(arm, S, 'survived'))
        for k in ('meltdowns', 'flights', 'catastrophes'):
            res[f'{k}_S2_3'] = contrast(lambda arm: (arr(arm, 2.0, k) + arr(arm, 3.0, k)) / 2)
        out[os.path.basename(f)] = res
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
