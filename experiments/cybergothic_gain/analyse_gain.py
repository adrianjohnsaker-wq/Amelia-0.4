"""Analysis for GAIN-1 (see REGISTRATION.md).  numpy only; imports the frozen SOLAR-1 helpers.
usage: analyse_gain.py SOLAR1_RESULTS GAIN_RESULTS [--out FILE] [--smoke]
Grid S = 0.8..2.0 (13 values).  g = 0.15 comes from the sealed SOLAR-1 file (closed and open arms), g in {0, 0.5, 1.5, 4} from the GAIN-1 file;
seeds 186000001-186000096 are shared (paired); seeds are resampled jointly across all cells.
Family of eight (Holm at 0.05):  GA_g  S50_closed(g) - S50_closed(0.15), two-sided;  GC_g  C1(g) = S50_closed(g) - S50_open(g), two-sided (supported if > 0)."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import pava, crossing, rng_for, holm
B = 20000
GRID = [round(0.8 + 0.1 * i, 1) for i in range(13)]
G_REF = 0.15
G_NEW = (0.0, 0.5, 1.5, 4.0)
ARMS = ('closed', 'open')


def read(p): return json.loads(lzma.decompress(open(p, 'rb').read()))


def build(solar, gain, smoke=False):
    rows = [dict(r, g=G_REF) for r in solar if r['arm'] in ARMS and r['S'] in GRID] + [r for r in gain if r['S'] in GRID]
    seeds_ref = sorted({r['seed'] for r in rows if r['g'] == G_REF}); seeds_new = sorted({r['seed'] for r in rows if r['g'] != G_REF})
    if smoke: seeds_ref = seeds_ref[:len(seeds_new)]
    else: assert seeds_ref == seeds_new, 'seed sets differ'
    surv, capped = {}, {}
    for g in (G_REF,) + G_NEW:
        for arm in ARMS:
            surv[(g, arm)] = np.full((len(GRID), len(seeds_new)), np.nan); capped[(g, arm)] = np.zeros((len(GRID), len(seeds_new)))
    for r in rows:
        seeds = seeds_ref if r['g'] == G_REF else seeds_new
        if r['seed'] not in seeds: continue
        i, j = GRID.index(r['S']), seeds.index(r['seed'])
        surv[(r['g'], r['arm'])][i, j] = r['survived']; capped[(r['g'], r['arm'])][i, j] = r['cap_first'] is not None
    for k, v in surv.items(): assert not np.isnan(v).any(), 'missing cells in ' + str(k)
    return seeds_new, surv, capped


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('solar'); ap.add_argument('gain'); ap.add_argument('--out'); ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--label', default='gain-1-v1')
    a = ap.parse_args()
    solar_rows, gain_rows = read(a.solar), read(a.gain)
    if a.smoke:                      # smoke test on a development file with a coarser grid; not used for any claim
        global GRID
        GRID = sorted({r['S'] for r in gain_rows} & {r['S'] for r in solar_rows})
    seeds, surv, capped = build(solar_rows, gain_rows, a.smoke)
    n = len(seeds); allidx = np.arange(n)
    S50 = lambda k, idx: crossing(GRID, pava(surv[k][:, idx].mean(1)), 0.5)
    out = dict(S_grid=GRID, n_seeds=n, cells={})
    for k in surv:
        m = surv[k].mean(1); c, f = crossing(GRID, pava(m), 0.5)
        out['cells'][f'g={k[0]}|{k[1]}'] = dict(survival=m.tolist(), S50=float(c), S50_flag=f, cap_hit_fraction=capped[k].mean(1).tolist())
    rng = rng_for(a.label)
    boot = {k: np.empty(B) for k in surv}
    for b in range(B):
        idx = allidx[rng.integers(0, n, n)]
        for k in surv: boot[k][b] = S50(k, idx)[0]
    for k in surv:
        out['cells'][f'g={k[0]}|{k[1]}']['S50_ci'] = [float(np.percentile(boot[k], 2.5)), float(np.percentile(boot[k], 97.5))]
    est = {k: out['cells'][f'g={k[0]}|{k[1]}']['S50'] for k in surv}
    def pv(d): return float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (len(d) + 1)))
    claims, ps = {}, {}
    for g in G_NEW:
        d = boot[(g, 'closed')] - boot[(G_REF, 'closed')]; e = est[(g, 'closed')] - est[(G_REF, 'closed')]
        claims[f'GA_g{g}'] = dict(estimate=float(e), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], p=pv(d)); ps[f'GA_g{g}'] = claims[f'GA_g{g}']['p']
        d = boot[(g, 'closed')] - boot[(g, 'open')]; e = est[(g, 'closed')] - est[(g, 'open')]
        claims[f'GC_g{g}'] = dict(estimate=float(e), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], p=pv(d)); ps[f'GC_g{g}'] = claims[f'GC_g{g}']['p']
        d1 = boot[(g, 'closed')] - boot[(g, 'open')] - (boot[(G_REF, 'closed')] - boot[(G_REF, 'open')])
        claims[f'sec_C1_change_g{g}'] = dict(estimate=float(est[(g, 'closed')] - est[(g, 'open')] - (est[(G_REF, 'closed')] - est[(G_REF, 'open')])),
                                             ci=[float(np.percentile(d1, 2.5)), float(np.percentile(d1, 97.5))], p=pv(d1))
        d2 = boot[(g, 'open')] - boot[(G_REF, 'open')]
        claims[f'sec_S50_open_shift_g{g}'] = dict(estimate=float(est[(g, 'open')] - est[(G_REF, 'open')]), ci=[float(np.percentile(d2, 2.5)), float(np.percentile(d2, 97.5))], p=pv(d2))
    claims['ref_C1_g0.15'] = dict(estimate=float(est[(G_REF, 'closed')] - est[(G_REF, 'open')]))
    out['claims'] = claims; out['holm'] = holm(ps); out['holm_family_size'] = len(ps)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
