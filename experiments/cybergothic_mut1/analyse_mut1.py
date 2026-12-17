"""MUT-1 analysis.  python3 analyse_mut1.py RESULTS.json.xz [--out OUT.json] [--label LABEL]
Registered claims A_p to F_p at the two S50 points p in {P_c, P_o}; everything else is descriptive.  numpy only."""
import argparse, collections, hashlib, json, lzma, math
import numpy as np

B_BOOT = 20000
W_LO, W_HI = 25, 50                  # primary window: post-founding births (25, 50]
N0 = 36                              # founders (the engine's birth counter includes them)
MIN_REACH = 20                       # reaching worlds needed in a cell for its novelty estimate to count
SAT_LIMIT = 0.9                      # mean observed fraction of the 10^3 trigram vocabulary above which a window is censored
CAP_FRAC, CENSOR_FRACTION = 0.95, 0.25
VOL_BAND = (0.8, 1.25)               # volume match accepted if constant/surplus per-action ratio lies here
POINTS = {'P_c': ('canonical', 1.2), 'P_o': ('open', 1.0)}
MATCHED_K = (0.3, 1.0, 3.0)
MATCHED = {('canonical', 1.2): {0.3: 0.24, 1.0: 0.49, 3.0: 0.85}, ('open', 1.0): {0.3: 0.07, 1.0: 0.20, 3.0: 0.46}}


def rng_for(label):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], 'big'))


def load(path):
    rows = json.load(lzma.open(path))
    seeds = sorted({r['seed'] for r in rows})
    pos = {s: i for i, s in enumerate(seeds)}
    cells = collections.defaultdict(list)
    for r in rows:
        cells[(r['arm'], r['S'], r['base'], r['K'])].append(r)
    z = {}
    for k, v in cells.items():
        assert len(v) == len(seeds), (k, len(v), len(seeds))
        v.sort(key=lambda r: r['seed'])
        n = len(v)
        tb = [r['tri_by_birth'] for r in v]
        reach = np.array([len(t) >= W_HI for t in tb])
        Y = np.array([t[W_HI - 1] - t[W_LO - 1] if len(t) >= W_HI else 0 for t in tb], float)
        frac_end = np.array([t[W_HI - 1] / 1000. if len(t) >= W_HI else np.nan for t in tb])
        Y2 = np.array([t[99] - t[49] if len(t) >= 100 else 0 for t in tb], float); reach2 = np.array([len(t) >= 100 for t in tb])
        Bp = np.array([r['births'] - N0 for r in v], float)
        z[k] = dict(n=n, surv=np.array([r['survived'] for r in v], float), reach=reach, Y=Y, frac_end=frac_end, Y2=Y2, reach2=reach2,
                    births=Bp, melt=np.array([r['melt'] for r in v], float), deaths=np.array([r['deaths'] for r in v], float),
                    gated=np.array([r['gated'] for r in v], float), actions=np.array([r['actions'] for r in v], float),
                    near_cap=np.array([max(r['pops']) >= CAP_FRAC * r['cap'] for r in v]),
                    pers=np.array([r['persisting'] for r in v], float), bw=np.array([r['births_window'] for r in v], float),
                    surv_b=np.array([r['survived'] for r in v]), hist100=[next((c['hist'] for c in r['tri_checks'] if c['births'] == 100), None) for r in v],
                    founding=v[0]['founding_hist'])
    return seeds, z


def nov(c, w):      # window (25,50] novelty per birth, ratio of sums over reaching worlds, seed weights w
    wr = w * c['reach']
    d = wr.sum()
    return (wr * c['Y']).sum() / (d * (W_HI - W_LO)) if d > 0 else np.nan


def meltrate(c, w):  # meltdowns per post-founding birth over the whole run
    d = (w * c['births']).sum()
    return (w * c['melt']).sum() / d if d > 0 else np.nan


def births_mean(c, w):  # post-founding births per world over the whole run (capacity)
    return (w * c['births']).sum() / w.sum()


def vol(c, w):       # f-gated mutation events per action
    return (w * c['gated']).sum() / (w * c['actions']).sum()


def jsd(p, q):
    p = np.asarray(p, float); q = np.asarray(q, float); p /= p.sum(); q /= q.sum(); m = (p + q) / 2
    f = lambda a, b: sum(x * math.log2(x / y) for x, y in zip(a, b) if x > 0)
    return 0.5 * f(p, m) + 0.5 * f(q, m)


def cell_flags(c):
    n_reach = int(c['reach'].sum())
    sat = float(np.nanmean(c['frac_end'])) if n_reach else float('nan')
    near = float(c['near_cap'].mean())
    return dict(n_reach=n_reach, reach_fraction=n_reach / c['n'], mean_vocab_fraction=sat, near_cap_fraction=near,
                reach_ok=n_reach >= MIN_REACH, saturated=bool(sat > SAT_LIMIT) if n_reach else False, cap_censored=near >= CENSOR_FRACTION)


def evaluable(cs):
    fl = [cell_flags(c) for c in cs]
    ok = all(f['reach_ok'] and not f['saturated'] and not f['cap_censored'] for f in fl)
    why = sorted({k for f in fl for k in ('reach_ok', 'saturated', 'cap_censored') if (k == 'reach_ok' and not f[k]) or (k != 'reach_ok' and f[k])})
    return ok, why


def holm(pv, alpha=0.05):
    order = sorted(pv, key=pv.get); out = {}; still = True
    for k, name in enumerate(order):
        thr = alpha / (len(order) - k); still = still and pv[name] <= thr
        out[name] = dict(p=pv[name], threshold=thr, supported=bool(still))
    return out


def boot_stat(fn, n, W):
    return np.array([fn(W[b]) for b in range(W.shape[0])])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='mut1-v1')
    a = ap.parse_args()
    seeds, z = load(a.results); n = len(seeds)
    rng = rng_for(a.label)
    W = np.empty((B_BOOT, n))
    for b in range(B_BOOT):
        W[b] = np.bincount(rng.integers(0, n, n), minlength=n)
    ones = np.ones(n)
    out = dict(n_seeds=n, seeds=[seeds[0], seeds[-1]], claims={}, volume={}, cells={})
    surplus = lambda arm, S, K: z[(arm, S, 0.0, K)]
    const = lambda arm, S, K: z[(arm, S, MATCHED[(arm, S)][K], 0.0)]

    claims, pvals = {}, {}
    for pn, (arm, S) in POINTS.items():
        c0, c1 = surplus(arm, S, 0.0), surplus(arm, S, 1.0)
        # volume match per K (per-action gated mutation events), accepted within VOL_BAND
        ok_k = []
        for K in MATCHED_K:
            r = vol(const(arm, S, K), ones) / vol(surplus(arm, S, K), ones)
            out['volume'][f'{pn}_K{K}'] = dict(ratio_const_over_surplus=float(r), matched=bool(VOL_BAND[0] <= r <= VOL_BAND[1]), c=MATCHED[(arm, S)][K])
            if VOL_BAND[0] <= r <= VOL_BAND[1]:
                ok_k.append(K)
        defs = {
            f'A_{pn}': ('novelty per birth (25,50]: K=1 minus K=0 (surplus-driven)', [c1, c0],
                         lambda w, c1=c1, c0=c0: nov(c1, w) - nov(c0, w)),
            f'B_{pn}': ('meltdowns per birth: K=1 minus K=0 (surplus-driven)', [c1, c0],
                         lambda w, c1=c1, c0=c0: meltrate(c1, w) - meltrate(c0, w)),
            f'E_{pn}': ('post-founding births per world: K=1 minus K=0 (surplus-driven)', [c1, c0],
                         lambda w, c1=c1, c0=c0: births_mean(c1, w) - births_mean(c0, w)),
        }
        if ok_k:
            cs_all = [surplus(arm, S, K) for K in ok_k] + [const(arm, S, K) for K in ok_k]
            defs[f'C_{pn}'] = ('novelty per birth (25,50]: surplus-driven minus volume-matched constant, mean over matched K=%s' % ok_k, cs_all,
                                lambda w, arm=arm, S=S, ok_k=ok_k: np.mean([nov(surplus(arm, S, K), w) - nov(const(arm, S, K), w) for K in ok_k]))
            defs[f'F_{pn}'] = ('post-founding births per world: surplus-driven minus volume-matched constant, mean over matched K=%s' % ok_k, cs_all,
                                lambda w, arm=arm, S=S, ok_k=ok_k: np.mean([births_mean(surplus(arm, S, K), w) - births_mean(const(arm, S, K), w) for K in ok_k]))
            defs[f'D_{pn}'] = ('meltdowns per birth: surplus-driven minus volume-matched constant, mean over matched K=%s' % ok_k, cs_all,
                                lambda w, arm=arm, S=S, ok_k=ok_k: np.mean([meltrate(surplus(arm, S, K), w) - meltrate(const(arm, S, K), w) for K in ok_k]))
        for name, (desc, cs, fn) in defs.items():
            ok, why = evaluable(cs)           # reach and saturation guards apply to the novelty claims only
            if not name.startswith(('A_', 'C_')):
                near = [cell_flags(c)['cap_censored'] for c in cs]
                ok, why = (not any(near)), (['cap_censored'] if any(near) else [])
            est = float(fn(ones))
            if not ok or math.isnan(est):
                claims[name] = dict(desc=desc, evaluable=False, reason=why or ['nan']); continue
            bs = boot_stat(fn, n, W); bs = bs[~np.isnan(bs)]
            p = min(1., 2 * (min((bs <= 0).sum(), (bs >= 0).sum()) + 1) / (len(bs) + 1))
            claims[name] = dict(desc=desc, evaluable=True, estimate=est, ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], p=float(p))
            pvals[name] = p
    out['holm'] = holm(pvals) if pvals else {}
    for name, h in out['holm'].items():
        claims[name].update(h)
    out['claims'] = claims

    # ---- descriptive table over every cell ----
    for k, c in sorted(z.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3])):
        fl = cell_flags(c)
        sw = c['births'].sum()
        j = [jsd(h, c['founding']) for h in c['hist100'] if h is not None]
        out['cells'][f'{k[0]}|S={k[1]}|base={k[2]}|K={k[3]}'] = dict(
            survival=float(c['surv'].mean()), post_founding_births_mean=float(c['births'].mean()), nov_25_50=float(nov(c, ones)), **fl,
            nov_50_100=float((c['Y2'] * c['reach2']).sum() / (50 * c['reach2'].sum())) if c['reach2'].sum() else None,
            melt_per_birth=float(meltrate(c, ones)), melt_share_of_deaths=float(c['melt'].sum() / max(1., c['deaths'].sum())),
            gated_per_action=float(vol(c, ones)), persisting_per_birth_surviving=float((c['pers'] * c['surv_b']).sum() / max(1., (c['bw'] * c['surv_b']).sum())),
            jsd_matrix_vs_founding_at_100=float(np.mean(j)) if j else None)
    s = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(s)
    print(json.dumps(out['claims'], indent=1, sort_keys=True)); print(json.dumps(out['volume'], indent=1))


if __name__ == '__main__':
    main()
