"""flow8 = flow7 plus a complete-graph condition and a gate-evaluation (cost) counter. Pinned sources unchanged.
flow7 = flow6 plus intermediate ladder levels (lev10, lev19) and coarse novelty counters
(zone-set and gate-set novelty, recorded in the same runs as exact-tuple novelty). Pinned sources unchanged.
flow6 = flow5 plus the open-topology condition (C7) and a rebuilt-orange sanity condition.
Desire as positive flow; processing by the Numogram tensor system. v4.

Pinned sources (byte-identical to commit 60bc57df):
  Numogram.py        SHA-256 2e341b4a139095518ba3e7390904ee590659923722f20dd2e741f68d8cdfdf83
  FullNumogram.py    SHA-256 b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8

Desire (positive flow), as in v3: intensity I; event probability sigmoid(b0 + b1*I).
On each event:
  1. raw amalgamation: K-walk over the total coupling graph W_t = W_d + W_p,
     next symbol proportional to W_t[s][.] + eps;
  2. desire endorses one pair ~ (W_t + eps): W_d[a][b] += 1;
  3. I <- (1 - lam) I + gam.
Event timing and intensity depend only on desire's stream, so they are identical across
processing conditions (checked in the analysis).

Processing (Numogram tensor system, live learning): for each event, the output starts at
the raw amalgamation's first symbol and each next zone is drawn by
TensorBasedNumogramSystem.transition(cur). That method draws from the Numogram's own
topology-masked scores (transition_tensor + zone_magnetism) and then LEARNS: it updates
transition_tensor and zone_magnetism on the edge it traversed. Each routed edge a -> b is
also written as a coupling: W_p[a][b] += kappa, which desire's walks then use.

Conditions (operator's six, mapped to the table):
  C1 Full                 desire on,  processing 'orange'  (live Numogram, sealed topology)
  C2 Flow alone           desire on,  processing 'none'
  C3 Numogram alone       desire off, processing 'orange'  (zero by construction: no events)
  C4 Both off             desire off, processing 'none'    (zero by construction)
  C5 Flow + shuffled      desire on,  processing 'shuffled' (degree-preserving rewire of the 29 gates)
  C6 Flow + random        desire on,  processing 'random'   (29 random gates, random weights)
Diagnostic (not gated, not a hypothesis):
  D1 Flow + Numogram, learning frozen: processing 'orange_frozen'.

Viability (v5, see AMENDMENT/REGISTRATION): an output is viable if every adjacent pair a -> b has
W_d[a][b] >= theta, where theta is the lower median of desire's nonzero coupling weights at
production time. Processing never writes W_d, so it satisfies this only by routing through
strongly endorsed couplings.
Novel: the output tuple has not been produced earlier in the run.
Output: novel viable amalgamations per 10^5 steps.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Numogram as NG  # noqa: E402  (pinned, 60bc57df)
import torch  # noqa: E402

N = 10
PARAMS = {
    "T": 20000,
    "K": 4,
    "eps": 0.05,
    "b0": -1.0,
    "b1": 0.1,
    "lam": 0.02,
    "gam": 0.5,
    "kappa": 1.0,
    "lr": 0.01,   # Numogram learning_rate (system default)
}


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def choose(rng, weights):
    total = sum(weights)
    r = rng.random() * total
    acc = 0.0
    for j, w in enumerate(weights):
        acc += w
        if r < acc:
            return j
    return len(weights) - 1


def _orange_edges():
    M = NG.MinimalBaseNumogram.TOPOLOGY_MASK
    T = NG.MinimalBaseNumogram.TRANSITION_MATRIX
    return [(i, j, float(T[i][j])) for i in range(N) for j in range(N) if M[i][j]]


import itertools as _it
import FullNumogram as _F


def second_order_new_edges():
    """Relations of relations: syzygy, current and gate composed with each other (pairs of F functions),
    derived only from FullNumogram. Excludes edges already in the orange topology."""
    fs = (_F.syzygy_of, _F.current_of, _F.gate_of)
    base = {(i, j) for i, j, _ in _orange_edges()}
    new = set()
    for a, b in _it.product(fs, repeat=2):
        for z in range(10):
            t = b(a(z))
            if (z, t) not in base:
                new.add((z, t))
    return sorted(new)


COMPOSITION_ORDER = None


def ladder_edges(k):
    """Orange plus the new edges of the first k second-order compositions, in the fixed order
    (syz after syz, syz after cur, syz after gate, cur after syz, cur after cur, cur after gate,
    gate after syz, gate after cur, gate after gate). k = 9 gives the open topology."""
    fs = (_F.syzygy_of, _F.current_of, _F.gate_of)
    base = {(i, j) for i, j, _ in _orange_edges()}
    chosen = []
    k_ = 0
    for a, b in _it.product(fs, repeat=2):
        if k_ == k:
            break
        for z in range(10):
            e = (z, b(a(z)))
            if e not in base and e not in chosen:
                chosen.append(e)
        k_ += 1
    return _orange_edges() + [(i, j, 0.0) for i, j in chosen]


def complete_edges():
    """Every zone wired to every zone (all 100 directed pairs, self-loops included). Orange weights are kept
    on orange edges; all other edges carry weight 0.0, as in the open topology."""
    base = {(i, j): w for i, j, w in _orange_edges()}
    return [(i, j, base.get((i, j), 0.0)) for i in range(10) for j in range(10)]


def open_edges():
    """Orange topology plus the second-order relation edges. Added edges carry no prior weight (0.0):
    they are reached through learned tensors and magnetism only."""
    return _orange_edges() + [(i, j, 0.0) for i, j in second_order_new_edges()]


def make_base(edges):
    """Base object with the interface TensorBasedNumogramSystem reads."""
    base = NG.MinimalBaseNumogram()
    mat = [[0.0] * N for _ in range(N)]
    mask = [[0] * N for _ in range(N)]
    for i, j, w in edges:
        mat[i][j] = w
        mask[i][j] = 1
    base.TRANSITION_MATRIX = mat
    base.TOPOLOGY_MASK = mask
    return base


def shuffled_edges(seed):
    """Degree-preserving double-edge swap of the non-loop gates; self-loops kept; weights carried."""
    rng = random.Random(seed * 104729 + 3)
    edges = _orange_edges()
    loops = [(i, j, w) for i, j, w in edges if i == j]
    rest = [[i, j, w] for i, j, w in edges if i != j]
    present = {(i, j) for i, j, _ in edges}
    for _ in range(20 * len(rest)):
        a, b = rng.sample(range(len(rest)), 2)
        (i1, j1, _), (i2, j2, _) = rest[a], rest[b]
        if i1 == i2 or j1 == j2:
            continue
        n1, n2 = (i1, j2), (i2, j1)
        if n1[0] == n1[1] or n2[0] == n2[1] or n1 in present or n2 in present:
            continue
        present.discard((i1, j1)); present.discard((i2, j2))
        present.add(n1); present.add(n2)
        rest[a][1] = j2
        rest[b][1] = j1
    return [(i, j, w) for i, j, w in rest] + loops


def random_edges(seed):
    """Same number of gates (29, including loops), random positions, weights uniform(0,1),
    with every zone given at least one outgoing gate."""
    rng = random.Random(seed * 15485863 + 7)
    k = len(_orange_edges())
    while True:
        cells = rng.sample([(i, j) for i in range(N) for j in range(N)], k)
        if len({i for i, _ in cells}) == N:
            break
    return [(i, j, rng.random()) for i, j in cells]


class FrozenSystem(NG.TensorBasedNumogramSystem):
    """Diagnostic: identical predictions, learning disabled."""

    def update_transition_tensor(self, current_zone, next_zone, intensity=1.0):
        return None

    def update_zone_magnetism(self, current_zone, next_zone):
        return None


def make_system(proc, seed, P):
    if proc == "orange":
        base = NG.MinimalBaseNumogram()
        return NG.TensorBasedNumogramSystem(base=base, learning_rate=P["lr"], seed=seed)
    if proc == "orange_frozen":
        base = NG.MinimalBaseNumogram()
        return FrozenSystem(base=base, learning_rate=P["lr"], seed=seed)
    if proc == "complete":
        return NG.TensorBasedNumogramSystem(base=make_base(complete_edges()), learning_rate=P["lr"], seed=seed)
    if proc == "lev10":
        return NG.TensorBasedNumogramSystem(base=make_base(ladder_edges(3)), learning_rate=P["lr"], seed=seed)
    if proc == "lev19":
        return NG.TensorBasedNumogramSystem(base=make_base(ladder_edges(6)), learning_rate=P["lr"], seed=seed)
    if proc == "open":
        return NG.TensorBasedNumogramSystem(base=make_base(open_edges()), learning_rate=P["lr"], seed=seed)
    if proc == "orange_rebuilt":
        return NG.TensorBasedNumogramSystem(base=make_base(_orange_edges()), learning_rate=P["lr"], seed=seed)
    if proc == "shuffled":
        return NG.TensorBasedNumogramSystem(base=make_base(shuffled_edges(seed)), learning_rate=P["lr"], seed=seed)
    if proc == "random":
        return NG.TensorBasedNumogramSystem(base=make_base(random_edges(seed)), learning_rate=P["lr"], seed=seed)
    raise ValueError(proc)


def run(seed, desire_on, proc, P=PARAMS):
    assert proc in ("none", "orange", "shuffled", "random", "orange_frozen", "open", "orange_rebuilt", "lev10", "lev19", "complete")
    K, eps, kappa, T = P["K"], P["eps"], P["kappa"], P["T"]
    system = None if proc == "none" else make_system(proc, seed, P)

    desire_rng = random.Random(seed * 7919 + 1)
    Wd = [[0.0] * N for _ in range(N)]
    Wp = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = novel = viable = novel_viable = 0
    gate_evals = 0
    set_arch = set(); edge_arch = set(); set_viable = edge_viable = 0
    routed = routed_endorsed = 0
    archive = set()

    for _ in range(T if desire_on else 0):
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

        if system is None:
            item = raw
        else:
            item = [raw[0]]
            cur = raw[0]
            for _k in range(K - 1):
                gate_evals += int(system.topology_mask[cur].sum().item())
                nxt = system.transition(cur)["to"]
                Wp[cur][nxt] += kappa
                routed += 1
                routed_endorsed += int(Wd[cur][nxt] > 0)
                item.append(nxt)
                cur = nxt

        # v5 viability: each adjacent coupling must be at or above the lower median of
        # desire's own nonzero coupling weights, computed from desire's graph only.
        pos = sorted(Wd[i][j] for i in range(N) for j in range(N) if Wd[i][j] > 0)
        theta = pos[(len(pos) - 1) // 2] if pos else float("inf")
        is_viable = all(Wd[a][b] >= theta for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)
        set_key = frozenset(item); edge_key = frozenset(zip(item[:-1], item[1:]))
        set_novel = set_key not in set_arch; edge_novel = edge_key not in edge_arch
        set_arch.add(set_key); edge_arch.add(edge_key)
        set_viable += int(is_viable and set_novel)
        edge_viable += int(is_viable and edge_novel)

        flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]

    gates_used = 0
    fallbacks = 0
    if system is not None:
        hist = system.transition_history
        gates_used = len({(h["from"], h["to"]) for h in hist})
        fallbacks = sum(int(h["fallback"]) for h in hist)

    return {
        "seed": seed,
        "desire": int(desire_on),
        "proc": proc,
        "events": events,
        "events_per_1k": 1000.0 * events / T,
        "viable": viable,
        "novel": novel,
        "novel_viable": novel_viable,
        "gate_evaluations": gate_evals,
        "novel_set_viable": set_viable,
        "novel_edge_viable": edge_viable,
        "novel_viable_per_1e5": 100000.0 * novel_viable / T,
        "novel_viable_per_event": (novel_viable / events) if events else None,
        "novel_per_event": (novel / events) if events else None,
        "viable_per_event": (viable / events) if events else None,
        "distinct_outputs": len(archive),
        "gates_used_by_processing": gates_used,
        "fallbacks": fallbacks,
        "numogram_edges": sum(1 for i in range(N) for j in range(N) if Wp[i][j] > 0),
        "desire_edges": sum(1 for i in range(N) for j in range(N) if Wd[i][j] > 0),
        "routed_endorsed_frac": (routed_endorsed / routed) if routed else None,
        "final_I": I,
    }


if __name__ == "__main__":
    import time
    t0 = time.time()
    for desire_on, proc in ((True, "none"), (True, "orange"), (True, "shuffled"), (True, "random"), (True, "orange_frozen"), (False, "orange")):
        r = run(8100, desire_on, proc)
        print("desire" if desire_on else "off", proc,
              {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()
               if k in ("events", "novel_viable", "novel_viable_per_1e5", "distinct_outputs", "gates_used_by_processing", "fallbacks", "numogram_edges", "routed_endorsed_frac")})
    print("seconds", round(time.time() - t0, 1))
