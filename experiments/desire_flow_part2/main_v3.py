"""Part 2 main pipeline (v3). Per-item walks, endogenous clock, 2x2 constrained-shuffle nulls.

gen  : python3 main_v3.py gen SUBSTRATE EPS START END OUT.npz
           orange: start uniform over NONDIRECT = {0,1,4,7,8,9} (AMENDMENT_1)
           warp  : start uniform over all ten zones (no absorbing set; unchanged)
analyze: python3 main_v3.py analyze SUBSTRATE EPS R OUT.json CHUNK.npz [CHUNK.npz ...]

Estimand: M = I(info; next | zone, clock), plug-in, in bits.
Clock = bitmask of open outgoing gate targets of the current zone (endogenous; from evolve_trait_step).
Interaction I = M_obs - M_A - M_B + M_C, with
  A = clock-shuffled (counterfactual), B = info-shuffled (realizable: info never enters the gate dynamics),
  C = both (counterfactual because clock is shuffled).
Null for I: R replicates, each drawing fresh A, B, C shuffles on the observed data.
Decision statistic: T = I_obs - median(I_null); two-sided empirical p = P(|I_r - med| >= |T|).
"""
import sys, json, random
import numpy as np
import preflight_peritem as P

K, L, NZ, MASKS = 2, 30, 10, 1024
NONDIRECT = [0, 1, 4, 7, 8, 9]

def gen(sub, eps, start, end, out):
    P.EPS = eps
    gates0, absorb = P.substrate(sub)
    transient = set(NONDIRECT) if sub == "orange" else (set(range(10)) - absorb)
    info_item, absorb_item = [], []
    r_item, r_zone, r_mask, r_next, r_t = [], [], [], [], []
    for i in range(start, end):
        rng = random.Random(1000003 * i + 17)
        info = rng.randrange(K)
        rows, at = P.run_item(gates0, absorb, transient, rng, K, L, info)
        info_item.append(info); absorb_item.append(-1 if at is None else at)
        for z, c, n, t in rows:
            r_item.append(i - start); r_zone.append(z); r_mask.append(sum(1 << x for x in c)); r_next.append(n); r_t.append(t)
    np.savez(out, info_item=np.array(info_item, dtype=np.int8), absorb_item=np.array(absorb_item, dtype=np.int16),
             r_item=np.array(r_item, dtype=np.int32), r_zone=np.array(r_zone, dtype=np.int8),
             r_mask=np.array(r_mask, dtype=np.int16), r_next=np.array(r_next, dtype=np.int8),
             start=start, end=end, eps=eps, sub=sub)

def load(files):
    parts = [np.load(f) for f in files]
    info_item, absorb_item, r_item, r_zone, r_mask, r_next = [], [], [], [], [], []
    off = 0
    for p in parts:
        n_items = int(p["end"]) - int(p["start"])
        info_item.append(p["info_item"]); absorb_item.append(p["absorb_item"])
        r_item.append(p["r_item"] + off); r_zone.append(p["r_zone"]); r_mask.append(p["r_mask"]); r_next.append(p["r_next"])
        off += n_items
    return dict(info_item=np.concatenate(info_item), absorb_item=np.concatenate(absorb_item),
                r_item=np.concatenate(r_item), zone=np.concatenate(r_zone).astype(np.int64),
                mask=np.concatenate(r_mask).astype(np.int64), nxt=np.concatenate(r_next).astype(np.int64))

def cmi(x, y, s, nx=K, ny=NZ, ns=NZ * MASKS):
    n = len(x)
    c = np.bincount((s * nx + x) * ny + y, minlength=ns * nx * ny).reshape(ns, nx, ny).astype(float)
    cs = c.sum(axis=(1, 2)); cxs = c.sum(axis=2); cys = c.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        term = c * np.log2(c * cs[:, None, None] / (cxs[:, :, None] * cys[:, None, :]))
    return float(np.nansum(term) / n)

def strata(zone, mask):
    return zone * MASKS + mask

def cell_values(D, info_row, mask_cur):
    return cmi(info_row, D["nxt"], strata(D["zone"], mask_cur))

def shuffled_clock(D, rng):
    m = D["mask"].copy()
    for z in range(NZ):
        idx = np.nonzero(D["zone"] == z)[0]
        if len(idx) > 1:
            m[idx] = D["mask"][rng.permutation(idx)]
    return m

def shuffled_info_rows(D, rng):
    perm = rng.permutation(len(D["info_item"]))
    return D["info_item"][perm][D["r_item"]].astype(np.int64)

def analyze(sub, eps, R, out, files):
    D = load(files)
    N = len(D["info_item"]); rows = len(D["zone"])
    info_row = D["info_item"][D["r_item"]].astype(np.int64)
    absorbed = D["absorb_item"][D["absorb_item"] >= 0]
    censored = float(np.mean(D["absorb_item"] < 0))
    walks_ge2 = np.bincount(D["r_item"], minlength=N)
    screen = float(np.mean(walks_ge2 >= 2))
    st = strata(D["zone"], D["mask"])
    items_in = {}
    for s_, i_ in zip(st.tolist(), D["r_item"].tolist()):
        items_in.setdefault(s_, set()).add(i_)
    eff = np.array([len(v) for v in items_in.values()])
    # diagnostic: I(info; clock | zone), clock as the 1024-valued bitmask
    I_ic = cmi(info_row, D["mask"], D["zone"], nx=K, ny=MASKS, ns=NZ)
    rng = np.random.default_rng(20260301)
    M_obs = cell_values(D, info_row, D["mask"])
    # Observed interaction: real clock as reference; cells A, B, C averaged over R shuffle draws.
    I_obs_draws, MA, MB, MC = [], [], [], []
    for r in range(R):
        mA = shuffled_clock(D, rng)
        iB = shuffled_info_rows(D, rng)
        a = cell_values(D, info_row, mA)     # real info, shuffled clock (counterfactual)
        b = cell_values(D, iB, D["mask"])    # shuffled info, real clock (realizable)
        c = cell_values(D, iB, mA)           # both shuffled (counterfactual)
        MA.append(a); MB.append(b); MC.append(c)
        I_obs_draws.append(M_obs - a - b + c)
    T_obs = float(np.mean(I_obs_draws))
    # Null: each replicate draws a reference clock by within-zone permutation (no coupling),
    # then computes the same four cells relative to that reference.
    I_null = []
    for r in range(R):
        ref = shuffled_clock(D, rng)
        ref_D = dict(D); ref_D["mask"] = ref
        m1 = cell_values(D, info_row, ref)
        mA = shuffled_clock(ref_D, rng)
        iB = shuffled_info_rows(D, rng)
        m_a = cell_values(D, info_row, mA)
        m_b = cell_values(D, iB, ref)
        m_c = cell_values(D, iB, mA)
        I_null.append(m1 - m_a - m_b + m_c)
    I_null = np.array(I_null)
    p_two = float((1 + np.sum(np.abs(I_null) >= abs(T_obs))) / (R + 1))
    def q(a, p): return float(np.quantile(np.array(a), p))
    lo, hi = q(I_null, 0.025), q(I_null, 0.975)
    res = dict(substrate=sub, eps=eps, R=R, N=N, rows=rows,
               absorbed_frac=float(len(absorbed) / N), censored_at_L=censored,
               absorption_quantiles={str(p): q(absorbed, p) for p in (0.05, 0.25, 0.5, 0.75, 0.95)} if len(absorbed) else None,
               walk_screen_ge2=screen, strata=len(eff), strata_n_ge50=int(np.sum(eff >= 50)),
               strata_n_min=int(eff.min()), strata_n_median=float(np.median(eff)),
               M_obs=M_obs, I_info_clock_given_zone=I_ic,
               M_A_mean=float(np.mean(MA)), M_B_mean=float(np.mean(MB)), M_C_mean=float(np.mean(MC)),
               I_obs=T_obs, I_null_quantiles={str(p): q(I_null, p) for p in (0.025, 0.25, 0.5, 0.75, 0.975)},
               I_null_mean=float(I_null.mean()), I_null_sd=float(I_null.std()),
               I_null_skew=float(((I_null - I_null.mean()) ** 3).mean() / (I_null.std() ** 3 + 1e-30)),
               p_two_sided=p_two,
               decision=("codetermination detected" if (p_two < 0.05 and (T_obs < lo or T_obs > hi)) else "not detected at alpha 0.05"))
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))



RARE = 1023   # pooled code for rare (zone, clock) strata; 1023 is unreachable as a real clock (zones have <= 4 out-gates)
POOL_MIN = 50

def apply_pool(D):
    """Pooling rule (registered): strata (zone, clock) with < POOL_MIN items are pooled into one RARE code, per zone.
    Applied once to the observed data before any shuffle, so shuffles permute pooled labels."""
    items = {}
    for i, z, c in zip(D["r_item"].tolist(), D["zone"].tolist(), D["mask"].tolist()):
        items.setdefault((z, c), set()).add(i)
    pre = sorted((len(v), (k[0], k[1])) for k, v in items.items())
    rare = {k for k, v in items.items() if len(v) < POOL_MIN}
    D["mask"] = np.array([RARE if (z, c) in rare else c for z, c in zip(D["zone"].tolist(), D["mask"].tolist())], dtype=np.int64)
    post = {}
    for i, z, c in zip(D["r_item"].tolist(), D["zone"].tolist(), D["mask"].tolist()):
        post.setdefault((z, c), set()).add(i)
    post_sizes = sorted(len(v) for v in post.values())
    return dict(pre_min=pre[0][0], pre_strata_below=[(n, k) for n, k in pre if n < POOL_MIN], post_min=post_sizes[0], post_strata=len(post))

def reps(files, r0, r1, out):
    """Resumable replicate block [r0, r1). Per-replicate seeds: 20260301 + r. Saves arrays to out (npz)."""
    D = load(files)
    apply_pool(D)
    info_row = D["info_item"][D["r_item"]].astype(np.int64)
    M_obs = cell_values(D, info_row, D["mask"])
    obs, MA, MB, MC, Ir = [], [], [], [], []
    for r in range(r0, r1):
        rng = np.random.default_rng(20260301 + r)
        mA = shuffled_clock(D, rng)
        iB = shuffled_info_rows(D, rng)
        a = cell_values(D, info_row, mA); b = cell_values(D, iB, D["mask"]); c = cell_values(D, iB, mA)
        MA.append(a); MB.append(b); MC.append(c); obs.append(M_obs - a - b + c)
        ref = shuffled_clock(D, rng)
        ref_D = dict(D); ref_D["mask"] = ref
        m1 = cell_values(D, info_row, ref)
        mA2 = shuffled_clock(ref_D, rng)
        iB2 = shuffled_info_rows(D, rng)
        m_a = cell_values(D, info_row, mA2); m_b = cell_values(D, iB2, ref); m_c = cell_values(D, iB2, mA2)
        Ir.append(m1 - m_a - m_b + m_c)
    np.savez(out, obs=np.array(obs), MA=np.array(MA), MB=np.array(MB), MC=np.array(MC), Ir=np.array(Ir), M_obs=M_obs)

def assemble(json_out, meta_files, parts):
    """Merge replicate blocks and compute the registered statistics."""
    D = load(meta_files)
    pool_report = apply_pool(D)
    N = len(D["info_item"]); rows = len(D["zone"])
    absorbed = D["absorb_item"][D["absorb_item"] >= 0]
    censored = float(np.mean(D["absorb_item"] < 0))
    walks_ge2 = np.bincount(D["r_item"], minlength=N)
    screen = float(np.mean(walks_ge2 >= 2))
    st = strata(D["zone"], D["mask"])
    items_in = {}
    for s_, i_ in zip(st.tolist(), D["r_item"].tolist()):
        items_in.setdefault(s_, set()).add(i_)
    eff = np.array([len(v) for v in items_in.values()])
    info_row = D["info_item"][D["r_item"]].astype(np.int64)
    I_ic = cmi(info_row, D["mask"], D["zone"], nx=K, ny=MASKS, ns=NZ)
    z = [np.load(p) for p in parts]
    obs = np.concatenate([p["obs"] for p in z]); Ir = np.concatenate([p["Ir"] for p in z])
    MA = np.concatenate([p["MA"] for p in z]); MB = np.concatenate([p["MB"] for p in z]); MC = np.concatenate([p["MC"] for p in z])
    M_obs = float(z[0]["M_obs"])
    R = len(Ir)
    T_obs = float(obs.mean())
    med = float(np.median(Ir))
    p_two = float((1 + np.sum(np.abs(Ir - med) >= abs(T_obs - med))) / (R + 1))
    lo, hi = np.quantile(Ir, 0.025), np.quantile(Ir, 0.975)
    def q(a, p): return float(np.quantile(a, p))
    res = dict(N=N, rows=rows, R=R, pooling=pool_report,
               absorbed_frac=float(len(absorbed) / N), censored_at_L=censored,
               absorption_quantiles={str(p): q(absorbed, p) for p in (0.05, 0.25, 0.5, 0.75, 0.95)} if len(absorbed) else None,
               walk_screen_ge2=screen, strata=len(eff), strata_n_ge50=int(np.sum(eff >= 50)),
               strata_n_min=int(eff.min()), strata_n_median=float(np.median(eff)),
               M_obs=M_obs, I_info_clock_given_zone=I_ic,
               M_A_mean=float(MA.mean()), M_B_mean=float(MB.mean()), M_C_mean=float(MC.mean()),
               I_obs_mean=T_obs, I_obs_sd_over_replicates=float(obs.std()),
               I_null_quantiles={str(p): q(Ir, p) for p in (0.025, 0.25, 0.5, 0.75, 0.975)},
               I_null_mean=float(Ir.mean()), I_null_sd=float(Ir.std()),
               I_null_skew=float(((Ir - Ir.mean()) ** 3).mean() / (Ir.std() ** 3 + 1e-30)),
               T_obs_centred=T_obs - med, p_two_sided=p_two,
               decision=("codetermination detected as a property of the registered coupling" if (p_two < 0.05 and (T_obs < lo or T_obs > hi)) else "not detected at alpha 0.05"))
    json.dump(res, open(json_out, "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))

if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen(sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif sys.argv[1] == "reps":
        reps(sys.argv[4:-1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[-1])
    elif sys.argv[1] == "assemble":
        idx = sys.argv.index("--parts")
        assemble(sys.argv[2], sys.argv[3:idx], sys.argv[idx+1:])
    elif sys.argv[1] == "analyze":
        analyze(sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6:])
