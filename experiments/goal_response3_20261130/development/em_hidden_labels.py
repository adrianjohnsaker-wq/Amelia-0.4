#!/usr/bin/env python3
"""DEVELOPMENT LOOK (unregistered; enters no result): can the four cue policies be recovered WITHOUT labels?
GOAL-RESPONSE-3 is supervised: its tables are fitted on episodes whose policy is known. This look hides the labels. A mixture of four learned partners (each a table of the
population's next answer given its last answer and the cue, with back-off and Dirichlet smoothing) is fitted by EM on unlabelled training episodes, and its components are compared
with the true policies afterwards (best matching of components to policies; adjusted Rand index). Two variants: 'symbols' (the answers are given: the best case for any unsupervised
reader) and 'visible' (only the answers the interface's field can register, that is, answers that are exits of its zone, and a table of the answer given the cue only).
Standard library only. python em_hidden_labels.py TRAINING_EPISODES.json.xz OUT.json"""
import itertools
import json
import lzma
import math
import random
import sys

ZONES = 10
TOPOLOGY_EXITS = {0: (0, 9), 1: (1, 2, 7, 8), 2: (3, 4, 5, 7), 3: (3, 6), 4: (1, 5, 7), 5: (1, 4, 6), 6: (3,), 7: (1, 2, 5, 8), 8: (1, 7, 9), 9: (0, 1, 9)}
ALPHA = 32.0
K = 4


def smooth(counter, prior):
    n = sum(counter.values())
    return [(counter.get(z, 0.0) + ALPHA * prior[z]) / (n + ALPHA) for z in range(ZONES)]


class Mixture(object):
    def __init__(self, variant):
        self.variant = variant
        self.pi = [1.0 / K] * K
        self.rows = [None] * K

    def fit_tables(self, data, resp):
        """M step: soft counts -> smoothed rows (symbols: (xp, y); visible: y only)."""
        n1 = [dict() for _ in range(K)]
        n2 = [dict() for _ in range(K)]
        n3 = [dict() for _ in range(K)]
        for e, (xs, ys) in enumerate(data):
            for k in range(K):
                w = resp[e][k]
                if w <= 0.0:
                    continue
                for t in range(len(xs)):
                    if self.variant == "visible" and xs[t] not in TOPOLOGY_EXITS[ys[t]]:
                        continue
                    xp = 0 if t == 0 else xs[t - 1]
                    n1[k][xs[t]] = n1[k].get(xs[t], 0.0) + w
                    d2 = n2[k].setdefault(ys[t], {})
                    d2[xs[t]] = d2.get(xs[t], 0.0) + w
                    d3 = n3[k].setdefault((xp, ys[t]), {})
                    d3[xs[t]] = d3.get(xs[t], 0.0) + w
        for k in range(K):
            base = smooth(n1[k], [1.0 / ZONES] * ZONES)
            rows = {}
            for y in range(ZONES):
                p2 = smooth(n2[k].get(y, {}), base)
                if self.variant == "visible":
                    rows[(None, y)] = p2
                else:
                    for xp in range(ZONES):
                        rows[(xp, y)] = smooth(n3[k].get((xp, y), {}), p2)
            self.rows[k] = rows
        self.pi = [max(1e-6, sum(resp[e][k] for e in range(len(data))) / len(data)) for k in range(K)]
        z = sum(self.pi)
        self.pi = [p / z for p in self.pi]

    def loglik(self, xs, ys):
        out = []
        for k in range(K):
            ll = math.log(self.pi[k])
            for t in range(len(xs)):
                if self.variant == "visible":
                    if xs[t] not in TOPOLOGY_EXITS[ys[t]]:
                        continue
                    row = self.rows[k][(None, ys[t])]
                else:
                    row = self.rows[k][(0 if t == 0 else xs[t - 1], ys[t])]
                ll += math.log(row[xs[t]])
            out.append(ll)
        return out


def posterior(lls):
    m = max(lls)
    w = [math.exp(v - m) for v in lls]
    z = sum(w)
    return [v / z for v in w]


def em(data, variant, rng, iters=40):
    resp = []
    for _ in data:
        g = [rng.gammavariate(1.0, 1.0) for _ in range(K)]
        z = sum(g)
        resp.append([v / z for v in g])
    mix = Mixture(variant)
    total = None
    for _ in range(iters):
        mix.fit_tables(data, resp)
        lls = [mix.loglik(xs, ys) for xs, ys in data]
        resp = [posterior(l) for l in lls]
        total = sum(max(l) + math.log(sum(math.exp(v - max(l)) for v in l)) for l in lls)
    return mix, resp, total


def best_matching(resp, labels):
    best = (-1, None)
    for perm in itertools.permutations(range(K)):
        acc = sum(1 for r, s in zip(resp, labels) if perm[max(range(K), key=lambda i: r[i])] == s) / len(labels)
        if acc > best[0]:
            best = (acc, perm)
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
    sum_comb = sum(c2(v) for v in cont.values())
    sa, sb = sum(c2(v) for v in ra.values()), sum(c2(v) for v in rb.values())
    expected = sa * sb / c2(n)
    maxi = (sa + sb) / 2.0
    return (sum_comb - expected) / (maxi - expected) if maxi != expected else 0.0


def main():
    episodes = json.load(lzma.open(sys.argv[1], "rt", encoding="utf-8"))
    by = {s: [e for e in episodes if e[0] == s] for s in range(K)}
    out = {"alpha": ALPHA, "note": "development look; unlabelled fit; evaluated against the true policies afterwards"}
    for per in (25, 50, 100, 200):
        chosen = [e for s in range(K) for e in by[s][:per]]
        random.Random(7).shuffle(chosen)
        data = [(e[2 - 1], e[2]) for e in chosen]       # (answers xs, cues ys)
        labels = [e[0] for e in chosen]
        res = {}
        for variant in ("symbols", "visible"):
            best = None
            for restart in range(8):
                mix, resp, total = em(data, variant, random.Random(1000 * per + restart))
                if best is None or total > best[0]:
                    best = (total, resp)
            acc, perm = best_matching(best[1], labels)
            pred = [max(range(K), key=lambda i: r[i]) for r in best[1]]
            res[variant] = {"accuracy_best_matching": round(acc, 4), "adjusted_rand": round(adjusted_rand(pred, labels), 4), "loglik": round(best[0], 1),
                            "confusion_component_by_policy": [[sum(1 for p, s in zip(pred, labels) if p == c and s == t) for t in range(K)] for c in range(K)]}
        out[str(per)] = {"episodes": len(chosen), **res}
        print(per, {v: (res[v]["accuracy_best_matching"], res[v]["adjusted_rand"]) for v in res}, flush=True)
    json.dump(out, open(sys.argv[2], "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
