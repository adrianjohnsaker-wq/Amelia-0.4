"""v6: output = flow (see SPEC_v6_ROUTING.md). Desire walk as v5; output built from routes between
consecutive desire targets through the canonical gates, with shortest-path routing (ties by W_p-weighted
gate sum) and non-gated jumps where no gate path exists.

With proc='none' the output is the raw desire walk, as in v5.
"""
import hashlib
import random
import sys
from collections import deque
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow12  # noqa: E402
from flow5 import N, PARAMS, sigmoid, choose, _orange_edges, shuffled_edges  # noqa: E402
from flow14 import spearman  # noqa: E402

STREAM_P = 0.1
KAPPA_EXT = 1.0
OUTER = (0, 3, 6, 9)
CANON_CELLS = [(i, j) for i, j, _w in _orange_edges()]
CANON_WEIGHTS = [w for _i, _j, w in _orange_edges()]


class Topology:
    """Routing graph built from an edge list (i, j, w). Self-loops are not used for routing."""

    def __init__(self, edges):
        self.GW = {(i, j): w for i, j, w in edges if i != j}
        self.ADJ = {z: sorted(j for (i, j) in self.GW if i == z) for z in range(N)}
        self.SP = {(a, b): self._shortest_paths(a, b) for a in range(N) for b in range(N) if a != b}

    def _shortest_paths(self, a, b):
        """All shortest gate paths a -> b (fewest gates), as node tuples. Empty if unreachable."""
        dist = {a: 0}
        q = deque([a])
        while q:
            u = q.popleft()
            for v in self.ADJ[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        if b not in dist:
            return []
        target = dist[b]
        out = []

        def dfs(path):
            u = path[-1]
            if len(path) - 1 == target:
                if u == b:
                    out.append(tuple(path))
                return
            for v in self.ADJ[u]:
                if dist.get(v) == len(path) and v not in path:
                    dfs(path + [v])

        dfs([a])
        return out


CANON_TOP = Topology(_orange_edges())
GATE_W = CANON_TOP.GW
SP = CANON_TOP.SP


def shuffled_topology(seed):
    """Degree-preserving shuffle of the canonical gates (flow5.shuffled_edges); weights carried."""
    return Topology(shuffled_edges(seed))


def _reachable_pairs(edges):
    adj = {z: set() for z in range(N)}
    for i, j, _w in edges:
        if i != j:
            adj[i].add(j)
    R = set()
    for s0 in range(N):
        seen = {s0}
        q = deque([s0])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        R |= {(s0, t) for t in seen if t != s0}
    return frozenset(R)


CANON_REACH = _reachable_pairs(_orange_edges())
REACH_MATCH_ATTEMPTS = 2000


def reach_matched_edges(seed):
    """Degree-preserving double-edge swaps of the canonical non-loop gates, accepted only if the set of
    reachable ordered pairs equals the canonical set (74 of 90). Self-loops and weights are carried.
    Deterministic per seed. Returns (edges, accepted_swaps)."""
    rng = random.Random(seed * 104729 + 11)
    edges = [tuple(e) for e in _orange_edges()]
    loops = [e for e in edges if e[0] == e[1]]
    rest = [e for e in edges if e[0] != e[1]]
    accepted = 0
    for _ in range(REACH_MATCH_ATTEMPTS):
        x, y = rng.sample(range(len(rest)), 2)
        (a, b, w1), (c, d, w2) = rest[x], rest[y]
        if a == d or c == b:
            continue
        present = {(i, j) for i, j, _ in rest}
        if (a, d) in present or (c, b) in present or (a, d) == (c, b):
            continue
        cand = list(rest)
        cand[x] = (a, d, w1)
        cand[y] = (c, b, w2)
        if _reachable_pairs(cand + loops) == CANON_REACH:
            rest = cand
            accepted += 1
    return rest + loops, accepted


def reach_matched_topology(seed):
    edges, _acc = reach_matched_edges(seed)
    return Topology(edges)


def _hop_histogram(edges):
    """Histogram of shortest gate-path hop counts over ordered pairs of distinct zones (non-loop gates)."""
    adj = {z: set() for z in range(N)}
    for i, j, _w in edges:
        if i != j:
            adj[i].add(j)
    h = [0] * (N + 1)
    for s0 in range(N):
        dist = {s0: 0}
        q = deque([s0])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        for t, d in dist.items():
            if t != s0:
                h[d] += 1
    return tuple(h)


CANON_HIST = _hop_histogram(_orange_edges())


def path_matched_edges(seed):
    """Degree-preserving double-edge swaps of the canonical non-loop gates, accepted only if BOTH the reachable
    set equals the canonical set AND the hop-count histogram equals the canonical histogram. The chain starts
    at the canonical state, which satisfies both, so every accepted state does too. Self-loops and weights are
    carried. Deterministic per seed. Returns (edges, accepted_swaps)."""
    rng = random.Random(seed * 611953 + 23)
    edges = [tuple(e) for e in _orange_edges()]
    loops = [e for e in edges if e[0] == e[1]]
    rest = [e for e in edges if e[0] != e[1]]
    accepted = 0
    for _ in range(REACH_MATCH_ATTEMPTS):
        x, y = rng.sample(range(len(rest)), 2)
        (a, b, w1), (c, d, w2) = rest[x], rest[y]
        if a == d or c == b:
            continue
        present = {(i, j) for i, j, _ in rest}
        if (a, d) in present or (c, b) in present or (a, d) == (c, b):
            continue
        cand = list(rest)
        cand[x] = (a, d, w1)
        cand[y] = (c, b, w2)
        full = cand + loops
        if _reachable_pairs(full) == CANON_REACH and _hop_histogram(full) == CANON_HIST:
            rest = cand
            accepted += 1
    return rest + loops, accepted


def path_matched_topology(seed):
    edges, _acc = path_matched_edges(seed)
    return Topology(edges)


def route(a, b, Wp, top=CANON_TOP):
    """Return (nodes, gates_traversed, is_jump). nodes starts with a."""
    if a == b:
        return (a,), [], False
    paths = top.SP[(a, b)]
    if not paths:
        return (a, b), [], True
    best = None
    for p in paths:
        gates = list(zip(p[:-1], p[1:]))
        score = sum(top.GW[g] + Wp[g[0]][g[1]] for g in gates)
        key = (-score, p)
        if best is None or key < best[0]:
            best = (key, p, gates)
    return best[1], best[2], False


def run_cfg(seed, cfg=None, P=PARAMS):
    c = {"proc": "flow", "gates": "canonical", "d": None, "stream": False, "stream_cells": "uniform", "record": "single"}
    c.update(cfg or {})
    if c["gates"] == "canonical":
        top = CANON_TOP
    elif c["gates"] == "shuffled":
        top = shuffled_topology(seed)
    elif c["gates"] == "reach_matched":
        top = reach_matched_topology(seed)
    elif c["gates"] == "path_matched":
        top = path_matched_topology(seed)
    elif c["gates"] == "density":
        top = Topology(flow12.density_edges(seed, c["d"]))
    else:
        raise ValueError(c["gates"])
    T, K, eps, kappa = P["T"], P["K"], P["eps"], P["kappa"]
    desire_rng = random.Random(seed * 7919 + 1)
    stream_rng = random.Random(seed * 40503 + 9)
    Wd = [[0.0] * N for _ in range(N)]
    Wp = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = novel = viable = novel_viable = 0
    gate_steps = jumps = length_sum = length1 = 0
    archive = set()
    digest = hashlib.sha256()
    S_out = [0.0] * N
    R_out = [0.0] * N
    X = [0] * N
    arrivals = 0

    for _ in range(T):
        if c["stream"] and stream_rng.random() < STREAM_P:
            if c["stream_cells"] == "uniform":
                i, j = divmod(stream_rng.randrange(N * N), N)
            else:
                i, j = stream_rng.choices(CANON_CELLS, weights=CANON_WEIGHTS)[0]
            Wp[i][j] += KAPPA_EXT
            S_out[i] += KAPPA_EXT
            arrivals += 1
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = desire_rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1
        Wt = [[Wd[i][j] + Wp[i][j] for j in range(N)] for i in range(N)]

        s = desire_rng.randrange(N)
        raw = [s]
        for _k in range(K - 1):
            s = choose(desire_rng, [Wt[s][j] + eps for j in range(N)])
            raw.append(s)

        if c["proc"] == "none":
            item = raw
            segments = []
        else:
            item = [raw[0]]
            segments = []
            for k in range(1, K):
                nodes, gates, is_jump = route(raw[k - 1], raw[k], Wp, top)
                item.extend(nodes[1:])
                segments.append((gates, is_jump))
                gate_steps += len(gates)
                jumps += int(is_jump)
                for (i, j) in gates:
                    if c["record"] == "single":
                        Wp[i][j] += kappa
                        R_out[i] += kappa
                    elif c["record"] != "none":
                        raise ValueError(c["record"])
        length_sum += len(item)
        length1 += int(len(item) == 1)

        pos = sorted(Wd[i][j] for i in range(N) for j in range(N) if Wd[i][j] > 0)
        theta = pos[(len(pos) - 1) // 2] if pos else float("inf")
        is_viable = all(Wd[a][b] >= theta for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        digest.update(repr(key).encode())
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)
        X[item[-1]] += 1

        flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]

    rho = spearman(S_out, R_out)
    S_total = sum(S_out)
    return {
        "events": events,
        "viable": viable,
        "novel": novel,
        "novel_viable": novel_viable,
        "novel_viable_per_event": (novel_viable / events) if events else None,
        "viable_per_event": (viable / events) if events else None,
        "distinct_outputs": len(archive),
        "gate_steps": gate_steps,
        "jumps": jumps,
        "mean_flow_length": (length_sum / events) if events else None,
        "length1": length1,
        "seq_digest": digest.hexdigest(),
        "stream_arrivals": arrivals,
        "stream_out": S_out,
        "routed_out": R_out,
        "exit_counts": X,
        "S_outer": sum(S_out[z] for z in OUTER),
        "S_total": S_total,
        "X_outer": sum(X[z] for z in OUTER),
        "X_total": sum(X),
        "unreachable_pairs": 90 - len(CANON_REACH) if c["gates"] == "canonical" else 90 - len(_reachable_pairs([(i, j, top.GW[(i, j)]) for (i, j) in top.GW])),
        "rho": rho,
    }
