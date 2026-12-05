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
"""
from __future__ import annotations

import numpy as np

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


def run_measures(run, sub, window=500, min_link_ticks=100):
    """Everything the dev probe records for one arm of one seed."""
    s = run.series
    out = {
        "arm": run.arm, "seed": run.seed,
        "alive": bool(s["n_alive"][-1] > 0), "n_alive": int(s["n_alive"][-1]),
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
