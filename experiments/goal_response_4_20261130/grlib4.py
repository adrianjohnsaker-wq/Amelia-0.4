"""GOAL-RESPONSE-4: the unlabelled mixture of hidden Markov partners (design: REGISTRATION.md). Python 3.8 compatible; numpy.

The population's answers are OBSERVED in training, as in GOAL-RESPONSE-3; only the policy label is hidden. Each class k is a GOAL-RESPONSE-3 style table
P_k(x_t | x_{t-1}, y_t) with back-off (x_{-1} = 0; smoothing ALPHA). The fit is EM over the classes with no labels. The readout is the mixture's causal predictive for
the population's next answer, with the class posterior updated by the interface's field evidence (G.field_likelihood), as in GOAL-RESPONSE-3's filter.
Imports the sealed GOAL-RESPONSE-3 and GOAL-RESPONSE-2 libraries unchanged."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GR3 = os.path.abspath(os.path.join(HERE, '..', 'goal_response3_20261130'))
if GR3 not in sys.path:
    sys.path.insert(0, GR3)
import grlib3 as G3  # noqa: E402  (GOAL-RESPONSE-3, which imports the sealed GOAL-RESPONSE-2 library)
G = G3.G

Z = G.ZONES
T = G.STEPS
ALPHA = 32.0
UNIF = np.full(Z, 1.0 / Z)
K_POLICIES = 4


def tables(C3):
    """C3[xp, y, x] soft counts of one class -> P3[xp, y, x] (back-off: (xp, y) -> y -> x -> uniform)."""
    C1 = C3.sum(axis=(0, 1))
    P1 = (C1 + ALPHA * UNIF) / (C1.sum() + ALPHA)
    C2 = C3.sum(axis=0)
    P2 = (C2 + ALPHA * P1[None, :]) / (C2.sum(axis=1)[:, None] + ALPHA)
    return (C3 + ALPHA * P2[None, :, :]) / (C3.sum(axis=2)[:, :, None] + ALPHA)


def fit_obs(xs, ys, K, seed, iters=100, tol=1e-10, fixed_w=None):
    """EM over K classes with the answers observed. xs, ys: (E, T) integer arrays (the population's answers and the interface's cues).
    fixed_w (E, K): the true labels, used ONLY for the labelled reference, after the reveal. Returns P3 (K, Z, Z, Z), pi, the likelihood trace."""
    rng = np.random.RandomState(seed)
    E = xs.shape[0]
    xprev = np.concatenate([np.zeros((E, 1), dtype=int), xs[:, :-1]], axis=1)
    P3 = np.stack([rng.dirichlet(np.ones(Z), size=(Z, Z)) for _ in range(K)])
    pi = np.full(K, 1.0 / K)
    trace = []
    prev = -np.inf
    w = fixed_w
    for it in range(iters):
        LL = np.zeros((E, K))
        for k in range(K):
            p = P3[k][xprev, ys, xs]
            LL[:, k] = np.log(np.maximum(p, 1e-300)).sum(axis=1)
        if fixed_w is None:
            lp = LL + np.log(pi)[None]
            mx = lp.max(axis=1, keepdims=True)
            tot = float((mx[:, 0] + np.log(np.exp(lp - mx).sum(axis=1))).sum())
            w = np.exp(lp - mx)
            w /= w.sum(axis=1, keepdims=True)
            pi = np.maximum(w.mean(axis=0), 1e-12)
            pi /= pi.sum()
        else:
            tot = float(np.sum(LL * fixed_w))
        trace.append(tot)
        for k in range(K):
            C3 = np.zeros((Z, Z, Z))
            np.add.at(C3, (xprev.ravel(), ys.ravel(), xs.ravel()), np.repeat(w[:, k], T))
            P3[k] = tables(C3)
        if it > 0 and abs(tot - prev) < tol * max(1.0, abs(tot)):
            break
        prev = tot
    return {"P3": P3, "pi": pi if fixed_w is None else np.full(K, 1.0 / K), "trace": trace, "iters": it + 1}


def best_obs(xs, ys, K, seeds, **kw):
    best = None
    for s in seeds:
        m = fit_obs(xs, ys, K, s, **kw)
        if best is None or m["trace"][-1] > best["trace"][-1]:
            best = m
    return best


def predictive(P3, pi, ell, ys):
    """Causal predictive P(x_t | cue y_t, field evidence before t) under the mixture. ell (E, T, Z): the field likelihood of each event; ys (E, T)."""
    E = ell.shape[0]
    K = P3.shape[0]
    fprev = [np.tile(np.eye(Z)[0], (E, 1)) for _ in range(K)]
    logw = np.tile(np.log(pi), (E, 1))
    out = np.zeros((E, T, Z))
    for t in range(T):
        lw = logw - logw.max(axis=1, keepdims=True)
        pw = np.exp(lw)
        pw /= pw.sum(axis=1, keepdims=True)
        preds = []
        mix = np.zeros((E, Z))
        for k in range(K):
            M = np.transpose(P3[k][:, ys[:, t], :], (1, 0, 2))
            pk = np.einsum("ex,exz->ez", fprev[k], M)
            preds.append(pk)
            mix += pw[:, k][:, None] * pk
        out[:, t] = mix
        for k in range(K):
            un = preds[k] * ell[:, t]
            ct = np.maximum(un.sum(axis=1), 1e-300)
            fprev[k] = un / ct[:, None]
            logw[:, k] += np.log(ct)
    return out


def forward_backward(P3k, ell, ys):
    """Scaled forward-backward for one class over episodes: log-likelihood of each episode's field evidence (E,)."""
    E = ell.shape[0]
    M = np.transpose(P3k[:, ys, :], (1, 2, 0, 3))
    c = np.zeros((E, T))
    fprev = np.zeros((E, Z))
    fprev[:, 0] = 1.0
    for t in range(T):
        pred = np.einsum("ex,exz->ez", fprev, M[:, t])
        un = pred * ell[:, t]
        ct = np.maximum(un.sum(axis=1), 1e-300)
        c[:, t] = ct
        fprev = un / ct[:, None]
    return np.log(c).sum(axis=1)


def hindsight_class(P3, pi, ell, ys):
    """Class of each episode under its whole field evidence (a classification from the interface's own evidence, after the fact)."""
    K = P3.shape[0]
    LL = np.stack([forward_backward(P3[k], ell, ys) for k in range(K)], axis=1) + np.log(pi)[None]
    return LL.argmax(axis=1)


def step_bits(pred, xs):
    """Mean bits a step over steps 2..24 (1-indexed; steps 1..T-1 here), per episode. The first step is unpredictable by construction (GOAL-RESPONSE-2/3)."""
    E = xs.shape[0]
    p = pred[np.arange(E)[:, None], np.arange(T)[None, :], xs]
    return -np.log2(np.maximum(p[:, 1:], 1e-9)).mean(axis=1)


def habit_bits(xs):
    out = []
    for e in range(xs.shape[0]):
        pred = np.array(G.habit_predictive(list(int(v) for v in xs[e])))
        p = pred[np.arange(T), xs[e]]
        out.append(float(-np.log2(np.maximum(p[1:], 1e-9)).mean()))
    return np.array(out)


def adjusted_rand(pred, truth):
    n = len(pred)
    cont = {}
    for a, b in zip(pred, truth):
        cont[(a, b)] = cont.get((a, b), 0) + 1
    ra, rb = {}, {}
    for (a, b), v in cont.items():
        ra[a] = ra.get(a, 0) + v
        rb[b] = rb.get(b, 0) + v
    c2 = lambda m: m * (m - 1) / 2.0
    sc = sum(c2(v) for v in cont.values())
    sa = sum(c2(v) for v in ra.values())
    sb = sum(c2(v) for v in rb.values())
    exp = sa * sb / c2(n)
    mx = (sa + sb) / 2.0
    return (sc - exp) / (mx - exp) if mx != exp else 0.0
