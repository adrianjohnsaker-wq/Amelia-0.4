"""Register 15: external stream on the canonical gates, exits read at a designated outer set.

A variant of flow14.run_cfg. With stream=False it reproduces flow14 (and flow12) exactly.
With stream=True and stream_cells='uniform' it reproduces flow14 with the stream on (checked on
consumed seed 8100 before sealing). New in this module:

  * stream_cells='canonical': each arrival's cell is drawn from the 29 canonical gates
    (flow5._orange_edges), with probability proportional to the gate's canonical weight w.
    Each arrival adds KAPPA_EXT = 1 to W_p[i][j] for that gate. Self-loops are included.
  * OUTER = (0, 3, 6, 9). X_outer counts outputs whose final zone is in OUTER; X_total counts all outputs.
    S_outer and S_total are the stream outflow from OUTER and in total; R likewise for routed outflow.

Viability reads only W_d and is unchanged. The stream writes W_p, which desire's walks read, so the
stream changes desire's event sequence (not its event count, which depends only on intensity).
"""
import hashlib
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Numogram as NG  # noqa: E402
import flow12  # noqa: E402
from flow5 import N, PARAMS, sigmoid, choose, make_base, _orange_edges  # noqa: E402
from flow14 import spearman  # noqa: E402

STREAM_P = 0.1
KAPPA_EXT = 1.0
OUTER = (0, 3, 6, 9)
CANON_CELLS = [(i, j) for i, j, _w in _orange_edges()]
CANON_WEIGHTS = [w for _i, _j, w in _orange_edges()]
DEFAULT = dict(flow12.DEFAULT, stream=False, stream_cells="uniform")


def run_cfg(seed, cfg=None, P=PARAMS):
    c = dict(DEFAULT)
    c.update(cfg or {})
    T, K, eps, kappa = P["T"], P["K"], P["eps"], P["kappa"]
    base = NG.MinimalBaseNumogram() if c["edges"] is None else make_base(c["edges"])
    system = NG.TensorBasedNumogramSystem(base=base, learning_rate=P["lr"], seed=seed)

    desire_rng = random.Random(seed * 7919 + 1)
    stream_rng = random.Random(seed * 40503 + 9)
    Wd = [[0.0] * N for _ in range(N)]
    Wp = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = novel = viable = novel_viable = same_as_prev = 0
    routed = returned = 0
    recent_pairs = deque(maxlen=flow12.WINDOW)
    archive = set()
    digest = hashlib.sha256()
    prev_key = None
    S_out = [0.0] * N
    R_out = [0.0] * N
    X = [0] * N
    arrivals = 0

    for _ in range(T):
        if c["stream"]:
            if stream_rng.random() < STREAM_P:
                if c["stream_cells"] == "uniform":
                    cell = stream_rng.randrange(N * N)
                    i, j = divmod(cell, N)
                elif c["stream_cells"] == "canonical":
                    i, j = stream_rng.choices(CANON_CELLS, weights=CANON_WEIGHTS)[0]
                else:
                    raise ValueError(c["stream_cells"])
                Wp[i][j] += KAPPA_EXT
                S_out[i] += KAPPA_EXT
                arrivals += 1
        p = sigmoid(P["b0"] + c["b1"] * I)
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

        item = [raw[0]]
        cur = raw[0]
        for _k in range(K - 1):
            nxt = system.transition(cur)["to"]
            routed += 1
            if (cur, nxt) in recent_pairs:
                returned += 1
            recent_pairs.append((cur, nxt))
            if c["record"] == "single":
                Wp[cur][nxt] += kappa
                R_out[cur] += kappa
            elif c["record"] != "none":
                raise ValueError(c["record"])
            item.append(nxt)
            cur = nxt

        X[item[-1]] += 1

        pos = sorted(Wd[i][j] for i in range(N) for j in range(N) if Wd[i][j] > 0)
        theta = pos[(len(pos) - 1) // 2] if pos else float("inf")
        is_viable = all(Wd[a][b] >= theta for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        if key == prev_key:
            same_as_prev += 1
        prev_key = key
        digest.update(repr(key).encode())
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)

        flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]

    rho = spearman(S_out, R_out)
    S_outer = sum(S_out[z] for z in OUTER)
    S_total = sum(S_out)
    X_outer = sum(X[z] for z in OUTER)
    X_total = sum(X)
    return {
        "events": events,
        "viable": viable,
        "novel": novel,
        "novel_viable": novel_viable,
        "novel_viable_per_event": (novel_viable / events) if events else None,
        "viable_per_event": (viable / events) if events else None,
        "routed": routed,
        "distinct_outputs": len(archive),
        "seq_digest": digest.hexdigest(),
        "stream_arrivals": arrivals,
        "stream_out": S_out,
        "routed_out": R_out,
        "exit_counts": X,
        "S_outer": S_outer,
        "S_total": S_total,
        "X_outer": X_outer,
        "X_total": X_total,
        "rho": rho,
    }


def cfg_for(name, seed):
    table = {
        "base": {},
        "stream": {"stream": True, "stream_cells": "canonical"},
        "stream_none": {"stream": True, "stream_cells": "canonical", "record": "none"},
    }
    return table[name]
