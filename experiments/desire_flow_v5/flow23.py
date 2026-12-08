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
ZERO_WP = [[0.0] * 10 for _ in range(10)]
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
    c = {"proc": "flow", "gates": "canonical", "d": None, "zeta": 0.0, "walk_reads_wp": True, "route_reads_wp": True, "stream": False, "stream_cells": "uniform", "record": "single"}
    c.update(cfg or {})
    if c["gates"] == "canonical":
        top = CANON_TOP
    elif c["gates"] == "shuffled":
        top = shuffled_topology(seed)
    elif c["gates"] == "reach_matched":
        top = reach_matched_topology(seed)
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
    ctl_rng = random.Random(seed * 15485863 + 31)
    ctl_archive = set()
    ctl_viable = ctl_novel = ctl_novel_viable = 0
    ctl_length_sum = 0
    uni_rng = random.Random(seed * 2750159 + 47)
    uni_archive = set()
    uni_viable = uni_novel = uni_novel_viable = 0
    uni_length_sum = 0
    conn_seen = {"CANON": set(), "WALK": set(), "UNI": set()}
    conn_total = {"CANON": 0, "WALK": 0, "UNI": 0}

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
        Wt = [[Wd[i][j] + (Wp[i][j] if c["walk_reads_wp"] else 0.0) for j in range(N)] for i in range(N)]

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
                nodes, gates, is_jump = route(raw[k - 1], raw[k], Wp if c["route_reads_wp"] else ZERO_WP, top)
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
        event_gates = sum(len(g) for g, _j in segments)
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
        canon_new = set(zip(item[:-1], item[1:]))
        if is_viable:
            d_new = canon_new - conn_seen["CANON"]
            conn_total["CANON"] += len(d_new)
            conn_seen["CANON"] |= d_new
        if c.get("control"):
            ctl = [item[0]]
            s_c = item[0]
            for _k in range(len(item) - 1):
                w = [0.0 if j == s_c else Wt[s_c][j] + eps for j in range(N)]
                s_c = choose(ctl_rng, w)
                ctl.append(s_c)
            assert len(ctl) == len(item)
            ctl_length_sum += len(ctl)
            c_viable = all(Wd[a][b] >= theta for a, b in zip(ctl[:-1], ctl[1:]))
            c_key = tuple(ctl)
            c_novel = c_key not in ctl_archive
            ctl_archive.add(c_key)
            ctl_viable += int(c_viable)
            ctl_novel += int(c_novel)
            ctl_novel_viable += int(c_viable and c_novel)
            if c_viable:
                d_new = set(zip(ctl[:-1], ctl[1:])) - conn_seen["WALK"]
                conn_total["WALK"] += len(d_new)
                conn_seen["WALK"] |= d_new
            uni = [item[0]]
            s_u = item[0]
            for _k in range(len(item) - 1):
                w = [0.0 if j == s_u else 1.0 for j in range(N)]
                s_u = choose(uni_rng, w)
                uni.append(s_u)
            assert len(uni) == len(item)
            uni_length_sum += len(uni)
            u_viable = all(Wd[a][b] >= theta for a, b in zip(uni[:-1], uni[1:]))
            u_key = tuple(uni)
            u_novel = u_key not in uni_archive
            uni_archive.add(u_key)
            uni_viable += int(u_viable)
            uni_novel += int(u_novel)
            uni_novel_viable += int(u_viable and u_novel)
            if u_viable:
                d_new = set(zip(uni[:-1], uni[1:])) - conn_seen["UNI"]
                conn_total["UNI"] += len(d_new)
                conn_seen["UNI"] |= d_new

        flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"] + c["zeta"] * event_gates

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
        "ctl_viable": ctl_viable,
        "ctl_novel": ctl_novel,
        "ctl_novel_viable": ctl_novel_viable,
        "ctl_distinct_outputs": len(ctl_archive),
        "ctl_mean_length": (ctl_length_sum / events) if events else None,
        "uni_viable": uni_viable,
        "uni_novel": uni_novel,
        "uni_novel_viable": uni_novel_viable,
        "uni_distinct_outputs": len(uni_archive),
        "uni_mean_length": (uni_length_sum / events) if events else None,
        "conn_canon": conn_total["CANON"],
        "conn_walk": conn_total["WALK"],
        "conn_uni": conn_total["UNI"],
    }
