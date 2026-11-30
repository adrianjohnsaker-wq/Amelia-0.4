#!/usr/bin/env python3
"""DEVELOPMENT LOOK 2 for GOAL-RESPONSE-4 (unregistered): K chosen by held-out likelihood, and a label-free naming rule read off the discovered classes' own relations."""
import json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hidden_prototype as H
Z = H.Z

def signature(P, pi):
    same = np.array([np.mean([P[k, y, y] for y in range(Z)]) for k in range(P.shape[0])])
    syz = np.array([np.mean([P[k, y, 9 - y] for y in range(Z)]) for k in range(P.shape[0])])
    return same, syz

def name_classes(P):
    """attend: the class that answers most in the cued zone; complement: of the rest, most in the syzygy; avoid: of the rest, least in the cued zone; indifferent: the rest."""
    K = P.shape[0]
    same, syz = signature(P, None)
    names = {}
    left = list(range(K))
    if left:
        k = max(left, key=lambda i: same[i]); names[k] = 0; left.remove(k)
    if left:
        k = max(left, key=lambda i: syz[i]); names[k] = 1; left.remove(k)
    if left:
        k = min(left, key=lambda i: same[i]); names[k] = 2; left.remove(k)
    for k in left:
        names[k] = 3
    return names

def main():
    episodes = json.load(lzma.open(sys.argv[1], "rt", encoding="utf-8"))
    ell, ys, xs, lab = H.regenerate(episodes, 92000000, False, 1000)
    test = slice(800, 1000); val = slice(600, 800)
    for N in (200, 600):
        fit = slice(0, N)
        res = {}
        for K in (2, 3, 4, 5, 6):
            best = None
            for r in range(5):
                m = H.em(ell[fit], ys[fit], K, "G", np.random.RandomState(7000 * N + 10 * K + r))
                if best is None or m["total"] > best["total"]:
                    best = m
            _, vll = H.posterior(best, ell[val], ys[val])
            rte, _ = H.posterior(best, ell[test], ys[test]); cte = rte.argmax(axis=1)
            names = name_classes(best["P"])
            named = np.array([names[c] for c in cte])
            res[K] = {"val_ll_per_episode": round(vll / 200, 3), "ari_test": round(H.adjusted_rand(cte.tolist(), lab[test].tolist()), 3), "naming_accuracy": round(float(np.mean(named == lab[test])), 3)}
        print(N, json.dumps(res), flush=True)
main()
