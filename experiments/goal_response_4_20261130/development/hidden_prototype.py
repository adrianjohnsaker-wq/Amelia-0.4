#!/usr/bin/env python3
"""DEVELOPMENT LOOK for GOAL-RESPONSE-4 (unregistered; enters no result): can a mixture fitted by EM on the interface's own field evidence, with no labels, recover the four cue policies?
Two mixtures of independent-step models keyed on the cue y (the interface's own zone): G (generic: a table P_k(x|y) per class) and R (relational: the interface's own relations, with
three weights per class for the answer in the cued zone, in its syzygy 9-y, or elsewhere, and a shared distribution over the rest). The evidence is the interface's field likelihood of
the partner's answer (what its events can register), regenerated from the stored training episodes. Python 3.8, numpy.
  python hidden_prototype.py TRAINING_EPISODES.json.xz [reseat]"""
import json
import lzma
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "goal_response_20261128"))
import grlib as G  # noqa: E402
import run_gr2 as R2  # noqa: E402

Z = 10
REL = np.full((Z, Z), 2, dtype=int)            # 0 same, 1 syzygy, 2 elsewhere
for y in range(Z):
    REL[y, y] = 0
    REL[y, 9 - y] = 1


def regenerate(episodes, base_seed, reseat, limit):
    numogram = G.load_numogram()
    E = min(limit, len(episodes))
    ell = np.zeros((E, G.STEPS, Z))
    ys = np.zeros((E, G.STEPS), dtype=int)
    xs = np.zeros((E, G.STEPS), dtype=int)
    lab = np.zeros(E, dtype=int)
    for i in range(E):
        s, x, _ = episodes[i]
        events, fed, _ = R2.stream_run(numogram, base_seed + 7 * i, reseat, x)
        assert fed == x
        for t, ev in enumerate(events):
            ell[i, t] = G.field_likelihood(ev)
            ys[i, t] = int(ev["origin"])
        xs[i] = x
        lab[i] = s
    return ell, ys, xs, lab


def step_like(P, ell, ys):
    """s[e,t,k] = sum_x ell[e,t,x] P[k,y_et,x]."""
    Py = P[:, ys, :]                                    # (K,E,T,Z)
    return np.einsum("ketx,etx->etk", Py, ell), Py


def em(ell, ys, K, kind, rng, iters=40, alpha=32.0):
    E = ell.shape[0]
    resp = rng.dirichlet(np.ones(K), size=E)
    q = np.full((Z, Z), 1.0 / 8)
    for y in range(Z):
        q[y, y] = 0.0
        q[y, 9 - y] = 0.0
    q = q / q.sum(axis=1, keepdims=True)
    P = None
    for it in range(iters):
        # M step from resp: counts need psi, so the first pass uses a flat table to get psi
        if P is None:
            P = np.full((K, Z, Z), 0.1)
        s, Py = step_like(P, ell, ys)
        psi = Py * ell[None] / np.maximum(s.transpose(2, 0, 1)[..., None], 1e-300)   # (K,E,T,Z)
        w = resp.T[:, :, None, None]                                                  # (K,E,1,1)
        wpsi = psi * w
        C = np.zeros((K, Z, Z))
        for y in range(Z):
            sel = ys == y
            C[:, y, :] = wpsi[:, sel, :].sum(axis=1)
        pi = np.maximum(resp.mean(axis=0), 1e-6)
        pi /= pi.sum()
        if kind == "G":
            marg = C.sum(axis=1) + alpha / Z
            marg = marg / marg.sum(axis=1, keepdims=True)
            P = (C + alpha * marg[:, None, :]) / (C.sum(axis=2, keepdims=True) + alpha)
        else:
            wk = np.zeros((K, 3))
            for r in range(3):
                wk[:, r] = (C * (REL == r)[None]).sum(axis=(1, 2))
            wk = (wk + 1.0) / (wk.sum(axis=1, keepdims=True) + 3.0)
            qq = (C.sum(axis=0) * (REL == 2)) + 1.0 * (REL == 2)
            q = qq / qq.sum(axis=1, keepdims=True)
            P = np.zeros((K, Z, Z))
            for k in range(K):
                P[k] = np.where(REL == 0, wk[k, 0], np.where(REL == 1, wk[k, 1], wk[k, 2] * q))
        s, _ = step_like(P, ell, ys)
        ll = np.log(np.maximum(s, 1e-300)).sum(axis=1) + np.log(pi)[None]             # (E,K)
        m = ll.max(axis=1, keepdims=True)
        tot = float((m[:, 0] + np.log(np.exp(ll - m).sum(axis=1))).sum())
        resp = np.exp(ll - m)
        resp /= resp.sum(axis=1, keepdims=True)
    return {"P": P, "pi": pi, "total": tot}


def posterior(model, ell, ys):
    s, _ = step_like(model["P"], ell, ys)
    ll = np.log(np.maximum(s, 1e-300)).sum(axis=1) + np.log(model["pi"])[None]
    m = ll.max(axis=1, keepdims=True)
    r = np.exp(ll - m)
    return r / r.sum(axis=1, keepdims=True), float((m[:, 0] + np.log(np.exp(ll - m).sum(axis=1))).sum())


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
    sc, sa, sb = sum(c2(v) for v in cont.values()), sum(c2(v) for v in ra.values()), sum(c2(v) for v in rb.values())
    exp = sa * sb / c2(n)
    mx = (sa + sb) / 2.0
    return (sc - exp) / (mx - exp) if mx != exp else 0.0


def matched_accuracy(pred, truth, K):
    """Many-to-one: each class takes the policy most frequent among its training episodes (given as pred/truth of the fitting set)."""
    return None


def main():
    episodes = json.load(lzma.open(sys.argv[1], "rt", encoding="utf-8"))
    reseat = len(sys.argv) > 2 and sys.argv[2] == "reseat"
    base = 92500000 if reseat else 92000000
    ell, ys, xs, lab = regenerate(episodes, base, reseat, 1000)
    print("regenerated", ell.shape, flush=True)
    test = slice(800, 1000)
    out = {}
    for N in (100, 200, 400, 800):
        fit = slice(0, N)
        row = {}
        for kind in ("G", "R"):
            best = None
            for r in range(6):
                m = em(ell[fit], ys[fit], 4, kind, np.random.RandomState(1000 * N + r))
                if best is None or m["total"] > best["total"]:
                    best = m
            rtr, _ = posterior(best, ell[fit], ys[fit])
            rte, _ = posterior(best, ell[test], ys[test])
            ctr, cte = rtr.argmax(axis=1), rte.argmax(axis=1)
            # matching from the fitting episodes' labels: each class -> its most frequent policy
            mp = {}
            for k in range(4):
                idx = np.where(ctr == k)[0]
                mp[k] = int(np.bincount(lab[fit][idx], minlength=4).argmax()) if len(idx) else 3
            acc = float(np.mean([mp[c] == t for c, t in zip(cte, lab[test])]))
            row[kind] = {"ari_test": round(adjusted_rand(cte.tolist(), lab[test].tolist()), 3), "accuracy_matched_on_training": round(acc, 3),
                         "classes_used_test": sorted(set(cte.tolist())), "pi": [round(float(v), 2) for v in best["pi"]]}
            if kind == "R":
                P = best["P"]
                row[kind]["same_syz_weights"] = [[round(float(P[k, 5, 5]), 3), round(float(P[k, 5, 4]), 3)] for k in range(4)]
        # the supervised ceiling for the same field evidence: classes = policies, tables fitted on the labels
        P = np.zeros((4, Z, Z))
        C = np.zeros((4, Z, Z))
        for s in range(4):
            idx = np.where(lab[fit] == s)[0]
            sl, Py = step_like(np.full((1, Z, Z), 0.1), ell[fit][idx], ys[fit][idx])
            psi = Py[0] * ell[fit][idx] / np.maximum(sl[..., 0][..., None], 1e-300)
            for y in range(Z):
                C[s, y, :] = psi[ys[fit][idx] == y].sum(axis=0)
        marg = C.sum(axis=1) + 32.0 / Z
        marg = marg / marg.sum(axis=1, keepdims=True)
        P = (C + 32.0 * marg[:, None, :]) / (C.sum(axis=2, keepdims=True) + 32.0)
        rte, _ = posterior({"P": P, "pi": np.full(4, 0.25)}, ell[test], ys[test])
        row["supervised_G_ceiling_accuracy"] = round(float(np.mean(rte.argmax(axis=1) == lab[test])), 3)
        out[N] = row
        print(N, json.dumps(row), flush=True)
    json.dump(out, open(os.path.join(HERE, "hidden_prototype_output%s.json" % ("_reseat" if reseat else "")), "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
