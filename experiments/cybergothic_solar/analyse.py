"""Analysis for SOLAR-1 (see REGISTRATION.md).  Reads one results file written by confirm.py.  numpy only.

Primary claims (two-sided, Holm step-down at 0.05 over the five):
  C1  S50(random closed) - S50(random open)
  C2  S50(canonical) - S50(random closed)
  P_arm (canonical, closed, open)  D = nu(S*) - nu(S_top), split-sample, nu = persisting innovations per birth in (100, 250]
"""
import argparse, hashlib, json, lzma, sys
import numpy as np

B = 20000
ARMS = ('canonical', 'closed', 'open')
BAND = (0.10, 0.90)
CENSOR_FRACTION = 0.25      # a cell is cap-censored if >= 25% of its runs ever hit the population cap
MIN_SURVIVORS_SELECTION = 5


def rng_for(label):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], 'big'))


def pava(y):
    """Increasing isotonic regression with equal weights."""
    blocks = []
    for v in y:
        blocks.append([float(v), 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            a = blocks.pop(); b = blocks.pop()
            blocks.append([(a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1]])
    out = []
    for m, n in blocks:
        out += [m] * n
    return np.array(out)


def crossing(Ss, iso, level):
    """Smallest S at which the isotonic curve reaches `level`, linear interpolation.  Returns (S, flag)."""
    if iso[0] >= level:
        return Ss[0], 'below_grid'
    for i in range(1, len(Ss)):
        if iso[i] >= level:
            lo, hi = iso[i - 1], iso[i]
            return Ss[i - 1] + (level - lo) / (hi - lo) * (Ss[i] - Ss[i - 1]), ''
    return Ss[-1], 'above_grid'


def load(path):
    rows = json.loads(lzma.decompress(open(path, 'rb').read()))
    Ss = sorted({r['S'] for r in rows}); seeds = sorted({r['seed'] for r in rows})
    d = {}
    for arm in ARMS:
        shape = (len(Ss), len(seeds))
        z = {k: np.zeros(shape) for k in ('surv', 'persist', 'births', 'alive', 'capped', 'melt', 'deaths')}
        for r in rows:
            if r['arm'] != arm: continue
            i, j = Ss.index(r['S']), seeds.index(r['seed'])
            z['surv'][i, j] = r['survived']; z['persist'][i, j] = r['persisting']; z['births'][i, j] = r['births_window']
            z['alive'][i, j] = r['alive']; z['capped'][i, j] = r['cap_first'] is not None
            z['melt'][i, j] = r['meltdowns']; z['deaths'][i, j] = r['deaths']
        d[arm] = z
    return Ss, seeds, d


def nu(z, idx, denom):
    """Persisting innovations per `denom` ('births' or 'alive') over surviving runs; shape (len(Ss),)."""
    s = z['surv'][:, idx]
    num = (z['persist'][:, idx] * s).sum(1); den = (z[denom][:, idx] * s).sum(1)
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(den > 0, num / den, np.nan)


def s50_boot(Ss, d, idx_boot):
    """S50 per arm for each bootstrap resample; idx_boot shape (B, n)."""
    out = {a: np.empty(len(idx_boot)) for a in ARMS}
    for a in ARMS:
        surv = d[a]['surv']
        for b, idx in enumerate(idx_boot):
            out[a][b] = crossing(Ss, pava(surv[:, idx].mean(1)), 0.5)[0]
    return out


def cell_status(Ss, z, seeds_idx):
    surv = z['surv'][:, seeds_idx].mean(1)
    iso = pava(surv)
    in_band = (iso >= BAND[0]) & (iso <= BAND[1])
    censored = z['capped'][:, seeds_idx].mean(1) >= CENSOR_FRACTION
    return surv, iso, in_band, censored


def peak_test(Ss, z, sel, est, denom, rng):
    surv, iso, in_band, censored = cell_status(Ss, z, np.arange(z['surv'].shape[1]))
    nu_sel = nu(z, sel, denom)
    n_surv_sel = z['surv'][:, sel].sum(1)
    cand = [i for i in range(len(Ss)) if in_band[i] and n_surv_sel[i] >= MIN_SURVIVORS_SELECTION and not np.isnan(nu_sel[i])]
    above = [i for i in range(len(Ss)) if iso[i] > BAND[1] and not censored[i]]
    res = dict(band=[Ss[i] for i in range(len(Ss)) if in_band[i]], censored=[Ss[i] for i in range(len(Ss)) if censored[i]])
    if not cand or not above:
        res.update(evaluable=False, reason='no band cell with >=%d selection-half survivors' % MIN_SURVIVORS_SELECTION
                   if not cand else 'no uncensored cell above the band')
        return res
    star = max(cand, key=lambda i: (nu_sel[i], -i)); top = above[-1]
    nu_est = nu(z, est, denom)
    D = nu_est[star] - nu_est[top]
    bs = np.empty(B)
    for b in range(B):
        idx = est[rng.integers(0, len(est), len(est))]
        v = nu(z, idx, denom)
        bs[b] = v[star] - v[top]
    ok = ~np.isnan(bs)
    bsv = bs[ok]
    p = min(1., 2 * (min((bsv <= 0).sum(), (bsv >= 0).sum()) + 1) / (len(bsv) + 1))
    res.update(evaluable=True, S_star=Ss[star], S_top=Ss[top], nu_star_sel=float(nu_sel[star]), nu_star_est=float(nu_est[star]),
               nu_top_est=float(nu_est[top]), D=float(D), ci=[float(np.percentile(bsv, 2.5)), float(np.percentile(bsv, 97.5))],
               p=float(p), boot_valid=int(ok.sum()))
    return res


def holm(pvals, alpha=0.05):
    order = sorted(pvals, key=pvals.get)
    out, still = {}, True
    for k, name in enumerate(order):
        thr = alpha / (len(order) - k)
        still = still and pvals[name] <= thr
        out[name] = dict(p=pvals[name], threshold=thr, supported=bool(still))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out')
    ap.add_argument('--label', default='solar-1-v1')
    a = ap.parse_args()
    Ss, seeds, d = load(a.results)
    n = len(seeds); all_idx = np.arange(n); half = n // 2
    sel, est = all_idx[:half], all_idx[half:]
    out = dict(S_grid=Ss, n_seeds=n, selection_seeds=[seeds[0], seeds[half - 1]], estimation_seeds=[seeds[half], seeds[-1]])
    # --- survival, S50, band width, cap diagnostics ---
    out['arms'] = {}
    for arm in ARMS:
        surv, iso, in_band, censored = cell_status(Ss, d[arm], all_idx)
        s50, f50 = crossing(Ss, iso, 0.5); s10, f10 = crossing(Ss, iso, 0.1); s90, f90 = crossing(Ss, iso, 0.9)
        alive = d[arm]['alive']
        cv = np.where(alive.mean(1) > 0, alive.std(1) / np.maximum(alive.mean(1), 1e-9), np.nan)
        out['arms'][arm] = dict(survival=surv.tolist(), isotonic=iso.tolist(), S50=s50, S50_flag=f50, S10=s10, S90=s90,
                                width_S10_S90=s90 - s10, cv_living=cv.tolist(),
                                cap_hit_fraction=d[arm]['capped'].mean(1).tolist(), censored=[Ss[i] for i in range(len(Ss)) if censored[i]],
                                nu_per_birth_all=nu(d[arm], all_idx, 'births').tolist(), nu_per_living_all=nu(d[arm], all_idx, 'alive').tolist(),
                                survivors=d[arm]['surv'].sum(1).tolist(),
                                nu_per_birth_unconditional=(d[arm]['persist'].sum(1) / np.maximum(d[arm]['births'].sum(1), 1)).tolist())
    # --- C1, C2: S50 contrasts, seeds resampled jointly across arms ---
    rng = rng_for(a.label + ':S50')
    idx_boot = [all_idx[rng.integers(0, n, n)] for _ in range(B)]
    sb = s50_boot(Ss, d, idx_boot)
    claims = {}
    for name, (x, y) in {'C1_closed_minus_open': ('closed', 'open'), 'C2_canonical_minus_closed': ('canonical', 'closed')}.items():
        diff = sb[x] - sb[y]; est_ = out['arms'][x]['S50'] - out['arms'][y]['S50']
        p = min(1., 2 * (min((diff <= 0).sum(), (diff >= 0).sum()) + 1) / (B + 1))
        claims[name] = dict(estimate=float(est_), ci=[float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))], p=float(p))
    for arm in ARMS:
        out['arms'][arm]['S50_ci'] = [float(np.percentile(sb[arm], 2.5)), float(np.percentile(sb[arm], 97.5))]
    # --- peak tests ---
    peaks = {}
    for arm in ARMS:
        peaks[arm] = {'primary_per_birth': peak_test(Ss, d[arm], sel, est, 'births', rng_for(a.label + ':peak:' + arm)),
                      'secondary_per_living': peak_test(Ss, d[arm], sel, est, 'alive', rng_for(a.label + ':peakL:' + arm))}
    out['peak_tests'] = peaks
    pv = {k: v['p'] for k, v in claims.items()}
    for arm in ARMS:
        if peaks[arm]['primary_per_birth'].get('evaluable'):
            pv['P_' + arm] = peaks[arm]['primary_per_birth']['p']
    out['claims'] = claims
    out['holm'] = holm(pv)
    out['holm_family_size'] = len(pv)
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)


if __name__ == '__main__':
    main()
