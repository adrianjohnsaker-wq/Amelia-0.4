#!/usr/bin/env python3
"""DEVELOPMENT LOOK 3 for GOAL-RESPONSE-4 (unregistered; enters no result).

An unlabelled mixture of K hidden Markov partners, fitted by EM on the interface's own field evidence. Each class k is a GOAL-RESPONSE-3 style partner:
the population's answer x_t is latent, with P_k(x_t | x_{t-1}, y_t) (counts with back-off, smoothing ALPHA, as GOAL-RESPONSE-3's table), and is observed only
through the field likelihood of the interface's event at step t (G.field_likelihood). The fit uses no labels: forward-backward per class, class responsibilities,
M-step on soft counts. The causal readout is the mixture's predictive for x_t given the cue y_t and the field evidence up to t-1, with the class posterior updated.
The labelled ceiling is the same model with the responsibilities fixed to the true policies (supervised), so the comparison isolates the cost of hiding labels.

  python hmm_mix.py cache TRAINING_EPISODES.json.xz cache.npz   # regenerate the interface's events (the 0.4 Numogram) once
  python hmm_mix.py run cache.npz                               # fits, validation for K, test readouts, the content-scrambled control
Standard library plus numpy; Python 3.8 compatible."""
import json
import lzma
import os
import random
import sys
import itertools

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hidden_prototype as H  # noqa: E402  (regenerate; the sealed GOAL-RESPONSE-2 library through it)
G = H.G
R2 = H.R2
Z = 10
T = G.STEPS
ALPHA = 32.0
UNIF = np.full(Z, 1.0 / Z)


def cache(path, out):
    episodes = json.load(lzma.open(path, "rt", encoding="utf-8"))
    ell, ys, xs, lab = H.regenerate(episodes, 92000000, False, len(episodes))
    scr_ell = np.zeros_like(ell)
    scr_ys = np.zeros_like(ys)
    scr_xs = np.zeros_like(xs)
    numogram = G.load_numogram()
    for i in range(len(episodes)):
        scr = R2.windowed(list(xs[i]), (92000000 + 7 * i) ^ 0x57)          # the content-scrambled partner: the same answers, permuted within windows of six
        events, fed, _ = R2.stream_run(numogram, 92000000 + 7 * i, False, scr)
        scr_xs[i] = scr
        scr_ys[i] = [int(e["origin"]) for e in events]
        scr_ell[i] = [G.field_likelihood(e) for e in events]
    np.savez_compressed(out, ell=ell, ys=ys, xs=xs, lab=lab, scr_ell=scr_ell, scr_ys=scr_ys, scr_xs=scr_xs)
    print("cached", ell.shape, "episodes; classes", np.bincount(lab), flush=True)


def tables(C3):
    """C3[xp, y, x] soft counts of one class -> P3[xp, y, x] (GOAL-RESPONSE-3's back-off: x | (xp, y) -> x | y -> x -> uniform)."""
    C1 = C3.sum(axis=(0, 1))
    P1 = (C1 + ALPHA * UNIF) / (C1.sum() + ALPHA)
    C2 = C3.sum(axis=0)
    P2 = (C2 + ALPHA * P1[None, :]) / (C2.sum(axis=1)[:, None] + ALPHA)
    P3 = (C3 + ALPHA * P2[None, :, :]) / (C3.sum(axis=2)[:, :, None] + ALPHA)
    return P3


def counts(XI, w, ys):
    """Expected transition counts C3[xp, y, x] of one class: XI (E, T, xp, x) weighted by the episode responsibilities w (E,)."""
    W = w[:, None, None, None] * XI
    C3 = np.zeros((Z, Z, Z))
    for y in range(Z):
        m = (ys == y).astype(float)
        C3[:, y, :] = np.einsum("et,etxz->xz", m, W)
    return C3


def forward_backward(P3k, ell, ys):
    """Scaled forward-backward for one class over all episodes. Returns the log-likelihood of each episode (E,) and the expected transitions XI (E, T, xp, x)."""
    E = ell.shape[0]
    M = np.transpose(P3k[:, ys, :], (1, 2, 0, 3))                 # (E, T, xp, x)
    F = np.zeros((E, T, Z))
    c = np.zeros((E, T))
    fprev = np.zeros((E, Z))
    fprev[:, 0] = 1.0                                             # the partner's answer before step 0 is the initial zone 0
    for t in range(T):
        pred = np.einsum("ex,exz->ez", fprev, M[:, t])
        un = pred * ell[:, t]
        ct = np.maximum(un.sum(axis=1), 1e-300)
        F[:, t] = un / ct[:, None]
        c[:, t] = ct
        fprev = F[:, t]
    B = np.ones((E, T, Z))
    for t in range(T - 2, -1, -1):
        v = ell[:, t + 1] * B[:, t + 1] / c[:, t + 1][:, None]
        B[:, t] = np.einsum("exz,ez->ex", M[:, t + 1], v)
    Fprev = np.empty((E, T, Z))
    Fprev[:, 0] = np.eye(Z)[0]
    Fprev[:, 1:] = F[:, :-1]
    XI = Fprev[:, :, :, None] * M * (ell * B / c[..., None])[:, :, None, :]
    XI = XI / np.maximum(XI.sum(axis=(2, 3), keepdims=True), 1e-300)
    return np.log(c).sum(axis=1), XI


def fit(ell, ys, K, seed, iters=80, tol=1e-9, fixed_w=None):
    """EM. fixed_w (E, K): the responsibilities are the true labels (the supervised ceiling); otherwise they are learned without labels."""
    rng = np.random.RandomState(seed)
    E = ell.shape[0]
    P3 = np.stack([rng.dirichlet(np.ones(Z), size=(Z, Z)) for _ in range(K)])
    pi = np.full(K, 1.0 / K)
    trace = []
    prev = -np.inf
    w = fixed_w
    for it in range(iters):
        LL = np.zeros((E, K))
        XIs = []
        for k in range(K):
            ll, XI = forward_backward(P3[k], ell, ys)
            LL[:, k] = ll
            XIs.append(XI)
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
            P3[k] = tables(counts(XIs[k], w[:, k], ys))
        if it > 0 and abs(tot - prev) < tol * max(1.0, abs(tot)):
            break
        prev = tot
    return {"P3": P3, "pi": pi if fixed_w is None else np.full(K, 1.0 / K), "trace": trace, "iters": it + 1}


def predictive(P3, pi, ell, ys):
    """Causal predictive P(x_t | cue y_t, field evidence before t) under the mixture (class posterior updated with the evidence)."""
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


def hindsight_class(P3, pi, ell, ys):
    """The class posterior of each episode under the whole of its field evidence (a classification, not a predictive)."""
    K = P3.shape[0]
    LL = np.stack([forward_backward(P3[k], ell, ys)[0] for k in range(K)], axis=1) + np.log(pi)[None]
    return LL.argmax(axis=1), LL


def step_bits(pred, xs):
    """Mean bits a step over steps 1..T-1 (the first step is unpredictable by construction, as in GOAL-RESPONSE-2/3)."""
    E = xs.shape[0]
    p = pred[np.arange(E)[:, None], np.arange(T)[None, :], xs]
    return -np.log2(np.maximum(p[:, 1:], 1e-9)).mean(axis=1)


def habit_bits(xs):
    """Per-episode mean bits a step (steps 1..T-1) of the habit reader (GOAL-RESPONSE-2's contraction of repetition)."""
    out = []
    for e in range(xs.shape[0]):
        pred = np.array(G.habit_predictive(list(xs[e])))
        p = pred[np.arange(T), xs[e]]
        out.append(float(-np.log2(np.maximum(p[1:], 1e-9)).mean()))
    return np.array(out)


def fit_obs(xs, ys, K, seed, iters=100, tol=1e-10, fixed_w=None):
    """EM over K classes, the answers OBSERVED in training as in GOAL-RESPONSE-3's training (the experimenter's labelled data, here with the policy label removed):
    each class is a Markov table P_k(x_t | x_{t-1}, y_t) with back-off (x_{-1} = 0). fixed_w (E, K): the true labels (the supervised ceiling)."""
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


def best_of(ell, ys, K, seeds, **kw):
    best = None
    for s in seeds:
        m = fit(ell, ys, K, s, **kw)
        if best is None or m["trace"][-1] > best["trace"][-1]:
            best = m
    return best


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


def run(path):
    d = np.load(path)
    ell, ys, xs, lab = d["ell"], d["ys"], d["xs"], d["lab"]
    sell, sys_, sxs = d["scr_ell"], d["scr_ys"], d["scr_xs"]
    tr, va, te = slice(0, 600), slice(600, 800), slice(800, 1000)
    out = {}
    # 0. the predictive is a proper distribution (rows sum to one) and the uniform reader scores log2(10)
    m1 = best_obs(xs[tr], ys[tr], 1, [21])
    pv = predictive(m1["P3"], m1["pi"], ell[va], ys[va])
    out["predictive_rows_sum_to_one"] = bool(np.allclose(pv.sum(axis=2), 1.0, atol=1e-6))
    # 1. EM monotonicity (observed answers; K = 4)
    m4 = fit_obs(xs[tr], ys[tr], 4, 1)
    t4 = np.array(m4["trace"])
    out["em_monotone_nondecreasing"] = bool(np.all(np.diff(t4) >= -1e-9 * np.abs(t4[:-1]).max()))
    out["em_iterations"] = m4["iters"]
    # 2. K on validation (unlabelled fits, 3 restarts each)
    kval = {}
    for K in (1, 2, 3, 4, 5):
        m = best_obs(xs[tr], ys[tr], K, [11, 12, 13])
        pv = predictive(m["P3"], m["pi"], ell[va], ys[va])
        kval[K] = round(float(step_bits(pv, xs[va]).mean()), 4)
    out["validation_bits_by_K"] = kval
    print("validation bits a step by K:", kval, flush=True)
    # 3. test readouts: unlabelled K = 1, unlabelled K = 4, the labelled ceiling (K = 4 with the true labels), habit
    mk = best_obs(xs[tr], ys[tr], 4, [31, 32, 33, 34])
    onehot = np.zeros((600, 4))
    onehot[np.arange(600), lab[tr]] = 1.0
    ms = fit_obs(xs[tr], ys[tr], 4, 41, fixed_w=onehot)
    te_pred = {
        "single_unlabelled_K1": step_bits(predictive(m1["P3"], m1["pi"], ell[te], ys[te]), xs[te]),
        "mixture_unlabelled_K4": step_bits(predictive(mk["P3"], mk["pi"], ell[te], ys[te]), xs[te]),
        "labelled_ceiling_K4": step_bits(predictive(ms["P3"], np.full(4, 0.25), ell[te], ys[te]), xs[te]),
    }
    te_pred["habit"] = habit_bits(xs[te])
    out["test_bits_a_step_mean"] = {k: round(float(np.mean(v)), 4) for k, v in te_pred.items()}
    out["test_mixture_minus_single"] = round(float(np.mean(te_pred["mixture_unlabelled_K4"] - te_pred["single_unlabelled_K1"])), 4)
    out["test_labelled_minus_mixture"] = round(float(np.mean(te_pred["labelled_ceiling_K4"] - te_pred["mixture_unlabelled_K4"])), 4)
    cls, _ = hindsight_class(mk["P3"], mk["pi"], ell[te], ys[te])
    truth = lab[te]
    best_acc = -1.0
    for perm in itertools.permutations(range(4)):
        acc = float(np.mean([perm[c] == t for c, t in zip(cls, truth)]))
        best_acc = max(best_acc, acc)
    out["test_recovery"] = {"ari": round(adjusted_rand(cls.tolist(), truth.tolist()), 3), "accuracy_matched_after_the_fact": round(best_acc, 3),
                            "class_sizes": np.bincount(cls, minlength=4).tolist(), "pi": [round(float(v), 3) for v in mk["pi"]]}
    # 4. control: the same unlabelled fit on the content-scrambled partner (the same answers, timing destroyed)
    mws = best_obs(sxs[tr], sys_[tr], 4, [31, 32, 33, 34])
    m1s = best_obs(sxs[tr], sys_[tr], 1, [21])
    gain_s = step_bits(predictive(mws["P3"], mws["pi"], sell[te], sys_[te]), sxs[te]) - step_bits(predictive(m1s["P3"], m1s["pi"], sell[te], sys_[te]), sxs[te])
    out["control_scrambled_mixture_minus_single_test"] = round(float(np.mean(gain_s)), 4)
    out["control_scrambled_habit_test"] = round(float(np.mean(habit_bits(sxs[te]))), 4)
    print(json.dumps(out, indent=1, sort_keys=True), flush=True)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "cache":
        cache(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "run":
        res = run(sys.argv[2])
        json.dump(res, open(os.path.join(HERE, "hmm_mix_output.json"), "w"), indent=1, sort_keys=True, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
