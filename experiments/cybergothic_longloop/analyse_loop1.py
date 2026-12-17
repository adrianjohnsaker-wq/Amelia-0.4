"""LOOP-1 analysis.  python3 analyse_loop1.py RESULTS.json.xz [--out OUT.json] [--label LABEL]
Twelve registered claims (S50 shifts and the Warp share of capture); everything else is descriptive.  numpy only; PAVA and crossing as in SOLAR-1 (imported unchanged)."""
import argparse, collections, hashlib, json, lzma, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cybergothic_solar'))
from analyse import pava, crossing, holm, rng_for      # SOLAR-1's sealed functions

B_BOOT = 20000
CAP_FRAC, CENSOR_FRACTION = 0.95, 0.25
CAP = 1500
UNIFORM_WARP = 0.2            # share of capture the two Warp zones would hold if capture were spread evenly over ten zones
LAMS = (0.01, 0.1)
ARMS_CLAIM = ('canonical', 'open')


def load(path):
    rows = json.load(lzma.open(path))
    seeds = sorted({r['seed'] for r in rows})
    S0s = sorted({r['S0'] for r in rows})
    cells = collections.defaultdict(list)
    for r in rows:
        cells[(r['arm'], r['kind'], r['LAM'], r['S0'])].append(r)
    z = {}
    for k, v in cells.items():
        assert len(v) == len(seeds), (k, len(v), len(seeds))
        v.sort(key=lambda r: r['seed'])
        z[k] = dict(surv=np.array([r['survived'] for r in v], float), births=np.array([r['births'] for r in v], float),
                    melt=np.array([r['melt'] for r in v], float), deaths=np.array([r['deaths'] for r in v], float),
                    near=np.array([max(r['pops']) >= CAP_FRAC * CAP for r in v]),
                    warp=np.array([np.nan if r['warp_share'] is None else r['warp_share'] for r in v]))
    return seeds, S0s, z


def s50(z, arm, kind, lam, S0s, w):
    surv = np.array([(w * z[(arm, kind, lam, S)]['surv']).sum() / w.sum() for S in S0s])
    iso = pava(surv)
    return crossing(S0s, iso, 0.5)


def wmean(x, w):
    m = ~np.isnan(x)
    return (w[m] * x[m]).sum() / w[m].sum() if w[m].sum() > 0 else np.nan


def censored_cells(z, arm, kind, lam, S0s):
    return [S for S in S0s if z[(arm, kind, lam, S)]['near'].mean() >= CENSOR_FRACTION]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='loop1-v1')
    a = ap.parse_args()
    seeds, S0s, z = load(a.results); n = len(seeds)
    rng = rng_for(a.label)
    W = np.empty((B_BOOT, n))
    for b in range(B_BOOT):
        W[b] = np.bincount(rng.integers(0, n, n), minlength=n)
    ones = np.ones(n)
    out = dict(n_seeds=n, S0_grid=S0s, claims={}, cells={}, s50={})
    # S50 for every (arm, kind, LAM)
    for arm in sorted({k[0] for k in z}):
        for kind, lam in sorted({(k[1], k[2]) for k in z if k[0] == arm}):
            s, flag = s50(z, arm, kind, lam, S0s, ones)
            out['s50'][f'{arm}|{kind}|{lam}'] = dict(S50=float(s), censored=flag or None, cap_censored_cells=censored_cells(z, arm, kind, lam, S0s))

    claims = {}
    def s50_claim(name, desc, arm, A, B):          # A, B = (kind, lam); statistic = S50(A) - S50(B)
        flags = [s50(z, arm, *A, S0s, ones)[1], s50(z, arm, *B, S0s, ones)[1]]
        cap_c = censored_cells(z, arm, *A, S0s) + censored_cells(z, arm, *B, S0s)
        if any(flags) or cap_c:
            claims[name] = dict(desc=desc, evaluable=False, reason=[f for f in flags if f] + (['cap_censored'] if cap_c else [])); return
        fn = lambda w: s50(z, arm, *A, S0s, w)[0] - s50(z, arm, *B, S0s, w)[0]
        bs = np.array([fn(W[b]) for b in range(B_BOOT)])
        finish(name, desc, fn(ones), bs)
    def finish(name, desc, est, bs):
        bs = bs[~np.isnan(bs)]
        p = min(1., 2 * (min((bs <= 0).sum(), (bs >= 0).sum()) + 1) / (len(bs) + 1))
        claims[name] = dict(desc=desc, evaluable=True, estimate=float(est), ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], p=float(p))

    for arm in ARMS_CLAIM:
        s50_claim(f'X_{arm}', f'{arm}: S50(expenditure only) minus S50(native): spending surplus without reinvesting raises the supply needed', arm, ('expend', 0.0), ('native', 0.0))
        for lam in LAMS:
            s50_claim(f'L_{arm}_{lam}', f'{arm}: S50(native) minus S50(loop, LAM={lam}): the loop lowers the supply needed', arm, ('native', 0.0), ('loop', lam))
            s50_claim(f'F_{arm}_{lam}', f'{arm}: S50(cost-matched replay) minus S50(loop, LAM={lam}): the loop beats the same capture schedule applied exogenously', arm, ('replay', lam), ('loop', lam))
    # Warp share of capture (loop, LAM = 0.1), averaged over S0 grid cells where the share is defined
    def warp_stat(arm, w):    # pooled over all S0 cells: mean Warp share of capture over the loop (LAM = 0.1) worlds that persisted
        num = den = 0.0
        for S in S0s:
            x = z[(arm, 'loop', 0.1, S)]['warp']; m = ~np.isnan(x)
            num += (w[m] * x[m]).sum(); den += w[m].sum()
        return num / den if den > 0 else np.nan
    fn1 = lambda w: warp_stat('canonical', w) - UNIFORM_WARP
    fn2 = lambda w: warp_stat('canonical', w) - warp_stat('open', w)
    for name, desc, fn, arms in (('W_uniform', 'canonical: Warp share of capture (loop, LAM=0.1) minus the uniform 0.2', fn1, ['canonical']),
                                 ('W_closed_open', 'Warp share of capture, canonical minus open (loop, LAM=0.1)', fn2, ['canonical', 'open'])):
        cap_c = [c for arm in arms for c in censored_cells(z, arm, 'loop', 0.1, S0s)]
        if cap_c:
            claims[name] = dict(desc=desc, evaluable=False, reason=['cap_censored']); continue
        bs = np.array([fn(W[b]) for b in range(B_BOOT)]); finish(name, desc, fn(ones), bs)
    pv = {k: v['p'] for k, v in claims.items() if v['evaluable']}
    h = holm(pv) if pv else {}
    for k, v in h.items(): claims[k].update(v)
    out['claims'] = claims

    for k, c in sorted(z.items()):
        out['cells']['|'.join(map(str, k))] = dict(survival=float(c['surv'].mean()), births=float(c['births'].mean()), melt_share_of_deaths=float(c['melt'].sum() / max(1., c['deaths'].sum())),
                                                   near_cap=float(c['near'].mean()), warp_share=float(np.nanmean(c['warp'])) if (~np.isnan(c['warp'])).any() else None)
    s = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(s)
    print(json.dumps(out['claims'], indent=1, sort_keys=True)); print(json.dumps(out['s50'], indent=1))

if __name__ == '__main__':
    main()
