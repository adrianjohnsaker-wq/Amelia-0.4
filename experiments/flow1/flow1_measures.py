"""FLOW-1, stage 0: the measures (DEVELOPMENT ONLY). Nothing here is registered.

Each function is the working definition in the design note's "Measures" table, written so that a test can check it on a case whose
answer is known. Threshold values (tau, delta, x, y, the retention count) are NOT set here: `suggest_thresholds` only proposes them
from null-arm runs, for the operator to freeze or not at registration.

Macro-states (the coarse-graining is the largest researcher choice in the design, so three are provided):
  'A'  loops alive (6 bins of the fraction of cells) x largest assemblage (0 | 1 | 2 | 3-4 | 5-8 | 9+) x mean store (thirds of s_max)
  'B'  loops alive x number of assemblages (same bins)
  'C'  loops alive x mean store x the substrate's mean form level (thirds of max_level); the last factor is the same in every arm
Reachable states = exp(Shannon entropy, in nats, of macro-state occupancy over the final window).
Capture index    = the largest share of the final window spent in one macro-state with at least one loop alive.
These two, and the classes built on them, are DIAGNOSTICS in this version: reachable states tracks population size (finding 5), so
the capture-versus-creative claim rests on the viability index instead.

Decisions of the operator that this module implements (see README.md):
  primary outcome   lifetime: the ticks the population lasted, censored at the horizon (`lifetime`), compared arm against arm within
                    each seed by a paired sign-flip test (`signflip_test`); P1 is R against N (one-sided), P2 is R against S (two-sided)
  variety           the viability index (`viability_index`): the share of perturbed forks of a run, taken some ticks before the
                    horizon, in which a loop is still alive at the horizon; creative or captured by `classify_v`
  dependence        on first differences, with the G5 gate at 28 of 32 planted and at most 4 of 32 noise (`g5_gate`)
Substrate descriptors for the pre-declared parameter-selection rule are in `substrate_stats`: they read the substrate alone, never an arm.

The entropy account (the operator's amendment of 7 December 2026, base materialism as entropy): `circulation` reads how fast energy goes
round the bound account from the substrate alone, and `entropy_account` (`run_account` for a Run) reads the whole ledger of a run as the
production of entropy (the heat series' rise), the speed at which it circulates, and how much of it passes through loops.
"""
from __future__ import annotations

import numpy as np

import flow1_model as fm

FRACTION_EDGES = np.array([1e-9, 0.05, 0.10, 0.20, 0.40])     # bin 0: no loop alive
GROUP_EDGES = np.array([1, 2, 3, 5, 9])
STORE_EDGES = np.array([1 / 3, 2 / 3])
CGS = ("A", "B", "C")


# --------------------------------------------------------------------------------------------------------------------------
# macro-states, reachable states, capture index, classes
# --------------------------------------------------------------------------------------------------------------------------

def macro_ids(run, sub, cg="A"):
    p, s = run.params, run.series
    n = s["n_alive"]
    nb = np.digitize(n / p.N, FRACTION_EDGES)
    mean_store = np.where(n > 0, s["total_store"] / np.maximum(n, 1) / p.s_max, 0.0)
    sb = np.digitize(mean_store, STORE_EDGES)
    if cg == "A":
        return (nb * 6 + np.digitize(s["largest"], GROUP_EDGES)) * 3 + sb
    if cg == "B":
        return nb * 6 + np.digitize(s["n_assem"], GROUP_EDGES)
    if cg == "C":
        return (nb * 3 + sb) * 3 + np.digitize(sub.mean_level / p.max_level, STORE_EDGES)
    raise ValueError("unknown coarse-graining " + repr(cg))


def reachable_states(ids):
    """Effective number of macro-states visited: exp of the Shannon entropy (nats) of their occupancy."""
    ids = np.asarray(ids)
    if len(ids) == 0:
        return 0.0
    counts = np.bincount(ids)
    pr = counts[counts > 0] / len(ids)
    return float(np.exp(-(pr * np.log(pr)).sum()))


def capture_index(ids, n_alive):
    """Share of the window spent in the dominant macro-state among those with at least one loop alive (0 if none)."""
    ids, n_alive = np.asarray(ids), np.asarray(n_alive)
    alive = n_alive > 0
    if not alive.any():
        return 0.0
    return float(np.bincount(ids[alive]).max() / len(ids))


def classify(alive_at_horizon, reach, dominant, tau, delta):
    """positive | capture | extinct | marginal  (marginal: alive, below tau, and not dominated by one state)."""
    if not alive_at_horizon:
        return "extinct"
    if reach >= tau:
        return "positive"
    if dominant > delta:
        return "capture"
    return "marginal"


def new_couplings(run, min_ticks):
    """Links, all of which are new (none exists at the start), that stood for at least min_ticks (open links count their age)."""
    return int((run.link_lifetimes >= min_ticks).sum() + (run.link_open_ages >= min_ticks).sum())


def lifetime(n_alive):
    """The primary outcome: how many ticks the population lasted. It is the first tick at which no loop is alive, or the horizon (the
    length of the series) if a loop is alive at the end, so it is censored at the horizon and its mean over seeds is the restricted
    mean lifetime. Nothing is born from an empty lattice, so the first empty tick is the last."""
    n = np.asarray(n_alive)
    dead = np.flatnonzero(n == 0)
    return int(dead[0]) if len(dead) else int(len(n))


def run_measures(run, sub, window=500, min_link_ticks=100):
    """Everything the dev probe records for one arm of one seed."""
    s = run.series
    out = {
        "arm": run.arm, "seed": run.seed,
        "alive": bool(s["n_alive"][-1] > 0), "n_alive": int(s["n_alive"][-1]),
        "lifetime": lifetime(s["n_alive"]),
        "extinct_at": (int(np.argmax(s["n_alive"] == 0)) if (s["n_alive"] == 0).any() else None),
        "released": int(s["released"].sum()), "uptake": int(s["uptake"].sum()),
        "deaths": int(s["deaths"].sum()), "births": int(s["births"].sum()), "links_formed": int(s["formed"].sum()),
        "new_couplings": new_couplings(run, min_link_ticks),
        "heat": int(run.final["heat"]),
        "mean_store_final": float(s["total_store"][-window:].sum() / max(int(s["n_alive"][-window:].sum()), 1)),
        "mean_alive_window": float(s["n_alive"][-window:].mean()),
        "largest_window": float(s["largest"][-window:].mean()),
    }
    for cg in CGS:
        ids = macro_ids(run, sub, cg)[-window:]
        out["reach_" + cg] = reachable_states(ids)
        out["dom_" + cg] = capture_index(ids, s["n_alive"][-window:])
    if run.forks is not None:                      # the run was forked: record the viability index and the size it was taken at
        v = viability_index(run.forks)
        out.update(fork_at=run.fork_at, n_alive_t0=int(s["n_alive"][run.fork_at - 1]) if run.fork_at else int(run.params.n0),
                   vi=v["vi"], vi_base=v["base"], vi_breadth=v["breadth"], vi_profile=v["profile"])
    return out


def suggest_thresholds(null_reach, null_dom, q_tau=0.90, q_delta=0.50):
    """Proposals only, from the surviving null-arm runs: tau at a high quantile of their reachable states (so that 'positive'
    means more variety than the null usually shows) and delta at the median of their dominant shares."""
    null_reach, null_dom = np.asarray(null_reach, float), np.asarray(null_dom, float)
    if len(null_reach) == 0:
        return {"tau": None, "delta": None, "n_null": 0}
    return {"tau": float(np.quantile(null_reach, q_tau)), "delta": float(np.quantile(null_dom, q_delta)), "n_null": int(len(null_reach))}


def rank_correlation(x, y):
    """Spearman's rank correlation, ties sharing their average rank; nan when either series is constant. Used by the probe to ask
    whether reachable states is only a proxy for population size."""
    def ranks(a):
        _, inv, cnt = np.unique(np.asarray(a, float), return_inverse=True, return_counts=True)
        return ((np.cumsum(cnt) - cnt) + (cnt - 1) / 2.0)[inv]
    rx, ry = ranks(x), ranks(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


# --------------------------------------------------------------------------------------------------------------------------
# the viability index: the capture-versus-creative measure that replaces raw occupancy entropy
# --------------------------------------------------------------------------------------------------------------------------

def viability_index(forks):
    """From {kind: [bool per replicate]} (run_arm with fork_at): the share of forks in which a loop is alive at the horizon.
      vi       the mean, over the perturbations of fm.BATTERY (cull, starve, thin, shift), of the share of replicates that survive:
               how much of a fixed battery of disturbances the population lives through, taken from the state some ticks before
               the horizon. 1 means it survives every disturbance in every replicate, 0 means none.
      base     the same share for the undisturbed fork ("none"): how reliable the population's own future is, whatever it faces.
      breadth  how many of the four perturbations it survives in at least half of the replicates (0 to 4).
      profile  the share per kind.
    A viability margin in the sense of Aubin's viability theory, read in four fixed directions and at one fixed distance in each."""
    profile = {k: float(np.mean(v)) for k, v in forks.items() if len(v)}
    kinds = [k for k in fm.BATTERY if k in profile]
    return {"vi": float(np.mean([profile[k] for k in kinds])) if kinds else float("nan"),
            "base": profile.get("none"), "breadth": int(sum(profile[k] >= 0.5 for k in kinds)), "profile": profile}


def classify_v(alive_at_horizon, vi, tau_v):
    """extinct | creative | captured. Among the runs with a loop alive at the horizon, creative when the viability index reaches
    tau_v (the population lives on under disturbances that would end an ordinary one), captured when it does not (it lives only
    as long as nothing changes). tau_v is proposed by `suggest_tau_v` and frozen at registration, not here."""
    if not alive_at_horizon:
        return "extinct"
    return "creative" if vi >= tau_v else "captured"


def suggest_tau_v(null_vi, q=0.90):
    """A proposal only: tau_v at a high quantile of the viability index of the surviving null-arm (N) runs, so that creative means
    more viable than the heat arm usually is. Returns (tau_v or None, number of null runs)."""
    null_vi = np.asarray(null_vi, float)
    null_vi = null_vi[np.isfinite(null_vi)]
    if len(null_vi) == 0:
        return None, 0
    return float(np.quantile(null_vi, q)), int(len(null_vi))


# --------------------------------------------------------------------------------------------------------------------------
# the paired comparison of two arms on a per-seed outcome
# --------------------------------------------------------------------------------------------------------------------------

def signflip_test(d, alternative="greater", n_mc=200000, seed=0, exact_max=16):
    """Paired sign-flip (randomisation) test of the mean of the per-seed differences d. Under the sharp null that the arm label
    makes no difference in any seed, each difference is as likely to be +x as -x. alternative 'greater' gives P(mean* >= mean) for
    P1 (R longer than N), 'two-sided' gives P(|mean*| >= |mean|) for P2. Zero differences carry no sign and are left out of the
    flipping. Exact (every sign pattern) when at most exact_max differences are non-zero, otherwise n_mc random patterns with the
    usual +1 correction. Descriptive on development seeds: nothing in it is a registered result."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    nz = d[d != 0]
    n, k = len(d), len(nz)
    mean = float(d.mean()) if n else float("nan")
    se = float(d.std(ddof=1) / np.sqrt(n)) if n > 1 else float("nan")
    out = {"n": int(n), "n_nonzero": int(k), "mean": mean, "se": se, "positive": int((d > 0).sum()), "negative": int((d < 0).sum())}
    if k == 0:
        return dict(out, p=1.0, exact=True)
    obs = float(nz.sum())
    if k <= exact_max:
        signs = ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1) * 2.0 - 1.0
        sums, exact = signs @ nz, True
    else:
        rng = np.random.default_rng(seed)
        parts, done = [], 0
        while done < n_mc:
            c = min(20000, n_mc - done)
            parts.append((rng.integers(0, 2, size=(c, k)) * 2.0 - 1.0) @ nz)
            done += c
        sums, exact = np.concatenate(parts), False
    tol = 1e-9 * max(1.0, abs(obs))
    if alternative == "greater":
        hits = int((sums >= obs - tol).sum())
    elif alternative == "less":
        hits = int((sums <= obs + tol).sum())
    elif alternative == "two-sided":
        hits = int((np.abs(sums) >= abs(obs) - tol).sum())
    else:
        raise ValueError("alternative must be 'greater', 'less' or 'two-sided'")
    return dict(out, p=(hits / len(sums)) if exact else (hits + 1) / (len(sums) + 1), exact=exact)


def holm_adjust(pvals):
    """Holm's step-down adjustment of a family of p-values, which holds the family-wise error rate whatever the dependence between the
    tests. With the p-values sorted ascending, the i-th (counting from 1) is multiplied by m - i + 1, capped at 1, and made
    non-decreasing by a running maximum. Returned in the order given. A hypothesis of the family is rejected at level alpha when its
    adjusted p-value is at most alpha. The three primary contrasts (P1, P2 and R minus P) are one family."""
    p = np.asarray(pvals, float)
    if p.ndim != 1 or len(p) == 0 or not np.all((p >= 0.0) & (p <= 1.0)):
        raise ValueError("holm_adjust wants a non-empty list of p-values in [0, 1]")
    m = len(p)
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(np.argsort(p, kind="stable")):
        running = max(running, min(1.0, (m - rank) * p[idx]))
        adjusted[idx] = running
    return adjusted.tolist()


# --------------------------------------------------------------------------------------------------------------------------
# substrate descriptors for the pre-declared selection rule (read the substrate alone: no arm, no loop)
# --------------------------------------------------------------------------------------------------------------------------

def substrate_stats(sub, n_perm=5, seed=0):
    """What the selection rule reads from a substrate.
      hot_cold       events per cell in the hot rows (cos(2*pi*row/L) > 0) over events per cell in the cold rows (< 0): the place
                     structure the influx gives. 1 when the influx is uniform.
      follow         share of events whose cell has a neighbour that broke down on the previous tick.
      follow_base    the same with the previous tick drawn at random (mean over n_perm draws): what the layout alone gives.
      follow_excess  follow - follow_base: the signature of the cascade, 0 without it, and the same at every geography.
      per_tick, fano mean and variance-to-mean ratio of the number of events per tick (they hardly move with the cascade: the
                     number of events is fixed by the influx, so the cascade changes where and when they fall, not how many)."""
    p, T, N = sub.params, sub.params.T, sub.params.N
    cosr = np.cos(2.0 * np.pi * np.arange(p.L) / p.L)
    per_row = np.bincount(np.asarray(sub.ev_cell) // p.L, minlength=p.L).astype(float)
    hot, cold = cosr > 0.01, cosr < -0.01
    hot_cold = float(per_row[hot].mean() / per_row[cold].mean()) if hot.any() and cold.any() and per_row[cold].sum() > 0 else float("nan")
    ev = np.zeros((T, N), bool)
    ev[np.repeat(np.arange(T), np.diff(sub.ev_ptr)), sub.ev_cell] = True
    nbr = np.empty((N, 4), np.int64)
    for c in range(N):
        x, y = divmod(c, p.L)
        for j, (dx, dy) in enumerate(fm.NEIGHBOURS):
            nbr[c, j] = ((x + dx) % p.L) * p.L + (y + dy) % p.L
    near = ev[:, nbr].any(axis=2)                       # near[t, c]: a neighbour of cell c broke down at tick t
    n_ev = int(ev[1:].sum())
    per_tick = np.diff(sub.ev_ptr).astype(float)
    if n_ev == 0 or T < 3:
        return {"hot_cold": hot_cold, "follow": float("nan"), "follow_base": float("nan"), "follow_excess": float("nan"),
                "per_tick": float(per_tick.mean()), "fano": float("nan")}
    follow = float((ev[1:] & near[:-1]).sum() / n_ev)
    rng = np.random.default_rng(seed)
    base = float(np.mean([(ev[1:] & near[:-1][rng.permutation(T - 1)]).sum() / n_ev for _ in range(n_perm)]))
    return {"hot_cold": hot_cold, "follow": follow, "follow_base": base, "follow_excess": follow - base,
            "per_tick": float(per_tick.mean()), "fano": float(per_tick.var() / per_tick.mean())}


# --------------------------------------------------------------------------------------------------------------------------
# the entropy account (the operator's amendment of 7 December 2026): the ledger read as the production and circulation of entropy
# --------------------------------------------------------------------------------------------------------------------------

BURN_IN = 1000        # ticks left out before an account is read: every cell starts at init_level, far from the level it settles at


def circulation(sub, burn_in=BURN_IN):
    """How fast energy goes round the bound account, read from the substrate alone (no arm, no loop), over ticks burn_in .. T-1.
      freed         quanta freed by breakdown per tick (events times e), mean
      stock         quanta bound in the cells at the end of a tick, mean
      omega_bound   freed / stock: the circulation speed of the bound account, per tick
      tau_bound     stock / freed: the mean time a quantum stays bound before a breakdown frees it (Little's law), 1 / omega_bound
      mean_level    the mean form level; overflow_share the share of the influx lost at the ceiling (nan without influx)
    With the influx fixed, what leaves the bound account per tick is fixed by conservation (the influx less the overflow), so a
    transmission of breakdown cannot change `freed`: it can change `stock`, and with it the speed."""
    p, T = sub.params, sub.params.T
    if not 0 <= burn_in < T:
        raise ValueError("burn_in must lie in 0..T-1")
    freed = float((np.diff(sub.ev_ptr)[burn_in:] * p.e).mean())
    stock = float(sub.bound_cells[burn_in:].mean())
    influx = p.n_in * p.e * T
    return {"freed": freed, "stock": stock,
            "omega_bound": freed / stock if stock > 0 else float("nan"),
            "tau_bound": stock / freed if freed > 0 else float("inf"),
            "mean_level": float(sub.mean_level[burn_in:].mean()),
            "overflow_share": float(sub.overflow_q.sum() / influx) if influx else float("nan")}


def loop_dissolution(sub, burn_in=BURN_IN):
    """How much faster the form breaks down under a loop than elsewhere, for the substrate a recomputing world made for itself
    (`Run.substrate` of a run with lam > 0, or of a world made to recompute): over ticks burn_in .. T-1,
      rate_under      events at cells with a loop on them, per such cell and tick (the loops standing when the tick's breakdown is tested)
      rate_elsewhere  events at the other cells, per such cell and tick
      ratio           rate_under / rate_elsewhere (nan when either is undefined)
      share_under     the share of all events that were at a cell with a loop
      occupied        the mean share of the cells that had a loop
    At lam = 0 the ratio is not 1: the loops are where the energy is (arm R) and their cells have a different form level. It is the
    rise of the ratio with lam that is the coupling's."""
    if sub.loops is None:
        raise ValueError("this substrate was not made by a recomputing world: there is no record of where the loops stood")
    p, T = sub.params, sub.params.T
    if not 0 <= burn_in < T:
        raise ValueError("burn_in must lie in 0..T-1")
    stood = int(sub.loops[burn_in:, 0].sum())
    under = int(sub.loops[burn_in:, 1].sum())
    events = int(np.diff(sub.ev_ptr)[burn_in:].sum())
    cells_elsewhere = p.N * (T - burn_in) - stood
    ru = under / stood if stood > 0 else float("nan")
    re_ = (events - under) / cells_elsewhere if cells_elsewhere > 0 else float("nan")
    return {"rate_under": ru, "rate_elsewhere": re_,
            "ratio": ru / re_ if (stood > 0 and events > under) else float("nan"),
            "share_under": under / events if events > 0 else float("nan"),
            "occupied": stood / (p.N * (T - burn_in))}


def entropy_account(series, p, initial_total, initial_held, burn_in=BURN_IN):
    """The ledger of one run read as an entropy account over ticks burn_in .. T-1. `series` is a run's series, `initial_total` and
    `initial_held` the quanta in the world and in the loops' holdings before the first tick.
      sigma       quanta dissipated per tick, the mean rise of the heat series: the production of entropy
      stock       quanta not yet dissipated (bound + held + flow = total - heat), mean at the start of a tick
      omega       sigma / stock: the circulation speed of the whole account, per tick; tau = stock / sigma is the mean time a quantum
                  stays undissipated (inf when nothing is dissipated)
      through     quanta that left the loops' holdings per tick: uptake less the change of held. With recycle off, that is what the
                  loops dissipate (upkeep, links, births, the ceiling and the remains of the dead)
      loop_share  through / sigma: the share of the entropy production that passed through loops (nan when sigma is 0)
      capture     uptake / (released + ambient): the share of the free supply that loops took (nan without a supply)
    Every line is an integer sum taken from the ledger's own series, so the identities hold exactly: over the whole run the sum of
    sigma is the final heat, and the stock plus the heat is the starting total plus the influx so far."""
    if p.recycle:
        raise ValueError("`through` is the loops' dissipation only when recycle is off")
    heat = np.asarray(series["heat"], np.int64)
    held = np.asarray(series["held"], np.int64)
    uptake = np.asarray(series["uptake"], np.int64)
    released = np.asarray(series["released"], np.int64)
    T = len(heat)
    if not 0 <= burn_in < T:
        raise ValueError("burn_in must lie in 0..T-1")
    after = initial_total + np.arange(1, T + 1, dtype=np.int64) * (p.n_in * p.e + p.ambient) - heat     # undissipated, end of each tick
    before = np.concatenate(([initial_total], after[:-1])).astype(np.int64)
    sigma = np.diff(heat, prepend=0)
    through = uptake - np.diff(held, prepend=initial_held)
    w = slice(burn_in, T)
    supply = int(released[w].sum()) + p.ambient * (T - burn_in)
    sig, stk = float(sigma[w].mean()), float(before[w].mean())
    return {"sigma": sig, "stock": stk,
            "omega": sig / stk if stk > 0 else float("nan"),
            "tau": stk / sig if sig > 0 else float("inf"),
            "through": float(through[w].mean()),
            "loop_share": float(through[w].sum() / sigma[w].sum()) if sigma[w].sum() > 0 else float("nan"),
            "capture": float(uptake[w].sum() / supply) if supply > 0 else float("nan")}


def run_account(run, sub, burn_in=BURN_IN):
    """`entropy_account` of a run made by flow1_model.run_arm (every loop starts with the store s0 and body_q)."""
    p = run.params
    held0 = p.n0 * (p.s0 + p.body_q)
    return entropy_account(run.series, p, sub.bound0 + held0, held0, burn_in)


# --------------------------------------------------------------------------------------------------------------------------
# dependence: lagged mutual information against 20 circular-shift surrogates (a 1-in-21 null flag rate)
# --------------------------------------------------------------------------------------------------------------------------

def mutual_information(x, y, nx=None, ny=None):
    x, y = np.asarray(x, np.int64), np.asarray(y, np.int64)
    nx = int(x.max()) + 1 if nx is None else nx
    ny = int(y.max()) + 1 if ny is None else ny
    j = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float)
    pxy = j / j.sum()
    px, py = pxy.sum(axis=1, keepdims=True), pxy.sum(axis=0, keepdims=True)
    nz = pxy > 0
    return float((pxy[nz] * np.log2(pxy[nz] / (px @ py)[nz])).sum())


def lagged_mi(x, y, lags, nx, ny):
    """Largest, over the lags, of the mutual information between y at t - lag and x at t (y leads x)."""
    return max(mutual_information(x[lag:], y[:-lag], nx, ny) for lag in lags)


def dependence_flag(x, y, lags=tuple(range(1, 9)), n_surr=20):
    """Flagged when the lagged information exceeds that of every one of n_surr circular shifts of y (null rate 1/(n_surr+1))."""
    x, y = np.asarray(x, np.int64), np.asarray(y, np.int64)
    nx, ny = int(x.max()) + 1, int(y.max()) + 1
    g0 = lagged_mi(x, y, lags, nx, ny)
    n = len(y)
    gs = np.array([lagged_mi(x, np.roll(y, (j * n) // (n_surr + 1)), lags, nx, ny) for j in range(1, n_surr + 1)])
    return {"g0": g0, "surrogate_max": float(gs.max()), "surrogate_mean": float(gs.mean()), "flagged": bool(g0 > gs.max())}


def plant_dependence(base, q, lag, rng, unrelated):
    """A partner series that copies `base` at `lag` with probability q and otherwise takes the value of `unrelated`, which must be an
    independent realisation of the same kind of series (a circular shift of `base` itself would sit inside the surrogate set and make
    the control too conservative). q = 0 is the noise control: the partner is `unrelated` throughout."""
    base, unrelated = np.asarray(base, np.int64), np.asarray(unrelated, np.int64)
    if len(unrelated) != len(base):
        raise ValueError("unrelated must have the length of base")
    copy = rng.random(len(base)) < q
    return np.where(copy, np.roll(base, lag), unrelated)


# --------------------------------------------------------------------------------------------------------------------------
# G5: the measure controls, as a gate
# --------------------------------------------------------------------------------------------------------------------------

G5_PLANTED, G5_LAG, G5_N, G5_X, G5_Y = 0.2, 3, 32, 28, 4      # coupling 0.2 at lag 3; at least 28 of 32 planted flagged, at most 4 of 32 noise


def first_difference_series(total_store, window=1000, bins=(0.25, 0.5, 0.75)):
    """The series the dependence measure is computed on: first differences of the population's total store over the last `window`
    ticks, in four quantile bins. None when it is unusable (not enough ticks, or the differences do not vary). The caller must also
    require that a loop was alive throughout the window, or the series describes an empty lattice."""
    total_store = np.asarray(total_store)
    if len(total_store) < window + 1:
        return None
    y = np.diff(total_store[-window - 1:])
    if y.std() == 0:
        return None
    return np.digitize(y, np.quantile(y, bins))


def g5_gate(series, q=G5_PLANTED, lag=G5_LAG, n=G5_N, x=G5_X, y=G5_Y, seed=1):
    """The gate on the dependence measure. `series` are integer series from usable runs (None entries are skipped); the first n are
    used. Each series is paired with another run's series, as the noise control's partner (q = 0 in plant_dependence) and as the
    unrelated filler of the planted coupling. The gate passes when the coupling planted at strength q and lag `lag` is flagged in at
    least x of the n series and the noise control in at most y. With fewer than n usable series it is not evaluated (pass is None):
    a design that cannot supply n usable series cannot be checked, which is a finding about the design."""
    usable = [np.asarray(s) for s in series if s is not None]
    out = {"n_usable": len(usable), "n": n, "q": q, "lag": lag, "x": x, "y": y}
    if len(usable) < n:
        return dict(out, evaluated=False, planted=None, noise=None, passed=None)
    usable = usable[:n]
    rng = np.random.default_rng(seed)
    flags = {}
    for label, strength in (("noise", 0.0), ("planted", q)):
        count = 0
        for i in range(n):
            others = [j for j in range(n) if j != i]
            j = others[int(rng.integers(len(others)))]
            count += dependence_flag(plant_dependence(usable[i], strength, lag, rng, usable[j]), usable[i])["flagged"]
        flags[label] = count
    return dict(out, evaluated=True, planted=flags["planted"], noise=flags["noise"], passed=bool(flags["planted"] >= x and flags["noise"] <= y))
