"""Register 14: external stream read back at exits. A variant of flow12.run_cfg with one addition.

With stream=False the function reproduces flow12.run_cfg exactly (checked on consumed seed 8100
before sealing). With stream=True:

  * Stream. At each of the T steps, a separate random source (stream_rng, seed*40503 + 9) draws
    u; with probability STREAM_P = 0.1 an arrival occurs, and its cell is drawn uniformly from the
    100 cells (a second draw). Each arrival adds KAPPA_EXT = 1 to W_p[i][j], the processing record,
    which desire's walks also read (W_t = W_d + W_p). The stream therefore changes desire's walks;
    its own draws do not share desire's or the processing random streams.
  * Stream outflow S[z]: total KAPPA_EXT written to cells whose source is z.
  * Routed outflow R[z]: total kappa written by routed passages whose source is z (record 'single').
  * Exit counts X[z]: number of outputs whose final zone is z (the process's final zone).
  * Readback: rho = Spearman correlation across the 10 zones between S and R, per run.

Viability is unchanged: it reads only W_d, and the stream never writes W_d.
"""
import hashlib
import math
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import torch  # noqa: E402
import Numogram as NG  # noqa: E402
import flow12  # noqa: E402
from flow5 import N, PARAMS, sigmoid, choose, make_base  # noqa: E402

STREAM_P = 0.1
KAPPA_EXT = 1.0
DEFAULT = dict(flow12.DEFAULT, stream=False)


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(x, y):
    if len(set(x)) < 2 or len(set(y)) < 2:
        return float("nan")
    return flow12.pearson(ranks(x), ranks(y))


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
                cell = stream_rng.randrange(N * N)
                i, j = divmod(cell, N)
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
    return {
        "events": events,
        "viable": viable,
        "novel": novel,
        "novel_viable": novel_viable,
        "novel_viable_per_event": (novel_viable / events) if events else None,
        "viable_per_event": (viable / events) if events else None,
        "novel_per_event": (novel / events) if events else None,
        "events_per_1k": 1000.0 * events / T,
        "routed": routed,
        "return_rate": (returned / routed) if routed else None,
        "saturation": (same_as_prev / events) if events else None,
        "distinct_outputs": len(archive),
        "seq_digest": digest.hexdigest(),
        "stream_arrivals": arrivals,
        "stream_out": S_out,
        "routed_out": R_out,
        "exit_counts": X,
        "rho": rho,
    }


def cfg_for(name, seed):
    table = {
        "base": {},
        "stream": {"stream": True},
        "stream_none": {"stream": True, "record": "none"},
    }
    return table[name]
