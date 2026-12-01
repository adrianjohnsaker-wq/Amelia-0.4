"""CYBERANIMA-1 run 2 (option b): the run-2 predictor, its surrogates, and the checks. Pure numpy; no engine.
Specified in SPEC_RUN_B.md (sections 3 to 5, 7 S0, 8 lag). Every constant below is the one the spec names."""
import math
import numpy as np

ZONES = 10
WINDOWS = (4, 8, 24)
ETA = 0.1
EPS = 1e-8
SHIFTS = 20
LN2 = math.log(2.0)


def cumulative(z):
    """Cumulative zone counts: row i counts the zones among the first i actions."""
    z = np.asarray(z)
    n = len(z)
    oh = np.zeros((n, ZONES))
    oh[np.arange(n), z] = 1.0
    return np.vstack([np.zeros((1, ZONES)), np.cumsum(oh, axis=0)])


def window_freqs(cum, idx):
    """Zone frequencies over the WINDOWS actions before each index idx (exclusive end). 30 columns."""
    out = []
    for w in WINDOWS:
        lo = np.maximum(idx - w, 0)
        cnt = cum[idx] - cum[lo]
        den = np.maximum(idx - lo, 1)[:, None]
        out.append(cnt / den)
    return np.hstack(out)


def train_losses(X, y):
    """Prequential multinomial logistic loss by AdaGrad, one pass in time order.
    X: (S, n, d) float64, one model per row S; y: (n,) int targets. Returns losses (S, n) in nats.
    Each action is scored before its own update."""
    S, n, d = X.shape
    theta = np.zeros((S, ZONES, d))
    G = np.zeros_like(theta)
    losses = np.empty((S, n))
    eye = np.eye(ZONES)
    for t in range(n):
        x = X[:, t, :]
        logit = np.einsum('scd,sd->sc', theta, x)
        logit -= logit.max(axis=1, keepdims=True)
        p = np.exp(logit)
        p /= p.sum(axis=1, keepdims=True)
        yt = y[t]
        losses[:, t] = -np.log(np.maximum(p[:, yt], 1e-300))
        g = (p - eye[yt])[:, :, None] * x[:, None, :]
        G += g * g
        theta -= ETA * g / (np.sqrt(G) + EPS)
    return losses


def directional_gain(tT, zT, tS, zS, shifts=SHIFTS):
    """Gain (bits per action) of the partner S's past over the target T's own past, with its surrogates.
    Target actions at times tT with zones zT; partner actions at times tS with zones zS (both sorted by time)."""
    tT = np.asarray(tT, dtype=float); tS = np.asarray(tS, dtype=float)
    zT = np.asarray(zT, dtype=int); zS = np.asarray(zS, dtype=int)
    n = len(zT)
    own = np.hstack([np.ones((n, 1)), window_freqs(cumulative(zT), np.arange(n))])
    idx = np.searchsorted(tS, tT, side='left')          # partner actions strictly before each target action
    nS = len(zS)
    ks = [0] + [int(round((s + 1) * nS / (shifts + 1))) for s in range(shifts)]
    part = np.stack([window_freqs(cumulative(np.roll(zS, -k)), idx) for k in ks])   # row 0 observed, rest surrogates
    X = np.concatenate([np.broadcast_to(own, (len(ks), n, own.shape[1])), part], axis=2)
    l_joint = train_losses(X, zT)
    l_own = train_losses(own[None], zT)[0]
    gains = (l_own[None, :] - l_joint).mean(axis=1) / LN2
    g0, gs = gains[0], gains[1:]
    return {'g0': float(g0), 'surrogate_mean': float(gs.mean()), 'surrogate_max': float(gs.max()),
            'corrected': float(g0 - gs.mean()), 'flagged': bool(g0 > gs.max()), 'shifts': ks[1:]}


def mutual_information(a, b, k=ZONES):
    """Plug-in mutual information in bits between two integer arrays with values in 0 to k-1."""
    joint = np.bincount(np.asarray(a) * k + np.asarray(b), minlength=k * k).reshape(k, k).astype(float)
    n = joint.sum()
    pj = joint / n
    pa = pj.sum(axis=1)
    pb = pj.sum(axis=0)
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / np.outer(pa, pb)[nz])).sum())


def lag_mi(z, lag):
    z = np.asarray(z)
    return mutual_information(z[lag:], z[:-lag])


def s0(z, rng, shifts=20):
    """S0: lag-1 order of a zone sequence against 20 shuffles. Passes if the observed value is above all of them."""
    z = np.asarray(z)
    obs = lag_mi(z, 1)
    sh = [lag_mi(rng.permutation(z), 1) for _ in range(shifts)]
    return {'pass': bool(obs > max(sh)), 'observed': obs, 'shuffle_mean': float(np.mean(sh)), 'shuffle_max': float(max(sh))}


def time_lag_mi(t, z, lag_units, rng, shifts=20):
    """Memory at a lag in model time: each action paired with the last action at or before t - lag_units.
    Returns the observed MI, the shuffle mean of the lagged labels, and their difference (bias-corrected)."""
    t = np.asarray(t, dtype=float); z = np.asarray(z, dtype=int)
    j = np.searchsorted(t, t - lag_units, side='right') - 1
    ok = j >= 0
    a = z[ok]; b = z[j[ok]]
    obs = mutual_information(a, b)
    sh = float(np.mean([mutual_information(a, rng.permutation(b)) for _ in range(shifts)]))
    return {'observed': obs, 'shuffle_mean': sh, 'corrected': obs - sh}


def binom_upper(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p), exact."""
    return float(sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))
