"""Programme 8-13: configurable variant of the v5 model (flow5) for the registers in
REGISTER_8_13_PROGRAMME.md.

With the default configuration, run_cfg reproduces flow5.run exactly (checked on a consumed
seed before sealing; see the registration). Each option changes one feature of the model:

  b1        intensity coefficient in the event probability sigma(b0 + b1*I)     (R8)
  endorse   'pos'  : desire endorses ~ (W_t + eps)            (flow5, positive)
            'lack' : desire endorses ~ 1 / (W_t + eps)       (rewards unconnected pairs)  (R8)
  record    'single'    : a routed edge a -> b adds kappa to W_p[a][b]   (flow5)
            'none'      : routing happens, but nothing is written to W_p  (R10)
            'inclusive' : kappa is split equally over every pair that the passage realises:
                          the gate (a,b), the syzygy-partner pair (9-a, 9-b), and every
                          pair (c,d) with c in the current of a and d in the current of b.
                          Total written per routed step is still kappa.        (R10)
  refrain   None or {'rho': decay per routed step, 'cap': ceiling on the pull}.
            Traversal counts Tm decay by (1 - rho) per routed step and gain 1 on each traversal.
            The processing scores gain min(Tm, cap) on each cell.           (R11)
  residual  if True, a slow summary Sig of visited zones is kept (decay mu per routed step)
            and its faithfulness to the trailing window is recorded. Sig is never read by
            any scoring step.                                               (R12)
  edges     None (canonical 29 gates) or an explicit list of (i, j, w) for the processing base.

Diagnostics recorded for every run: return_rate (share of routed steps that re-traverse a pair
seen in the previous 50 routed steps), saturation (share of events whose tuple equals the
previous event's tuple), seq_digest (SHA-256 of the whole output sequence), resid_r (mean
faithfulness over checkpoints, if residual is on).
"""
import hashlib
import math
import random
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import FullNumogram as FN  # noqa: E402  (pinned source, supplies the zone currents)
import Numogram as NG  # noqa: E402  (pinned)
import torch  # noqa: E402
import flow5  # noqa: E402
from flow5 import N, PARAMS, sigmoid, choose, _orange_edges, make_base, shuffled_edges  # noqa: E402

ZONE_CURRENT = {z: v["current"] for z, v in FN.INITIAL_ZONES.items()}  # encoding of Table 1
CURRENT_SETS = {}
for _z, _c in sorted(ZONE_CURRENT.items()):
    CURRENT_SETS.setdefault(_c, []).append(_z)

DEFAULT = {"b1": 0.1, "endorse": "pos", "record": "single", "refrain": None,
           "residual": False, "edges": None}
MU = 0.001          # residual summary decay per routed step (fixed)
CHECK_EVERY = 1000  # faithfulness checkpoint spacing, in routed steps (fixed)
WINDOW = 50         # return-rate window, in routed steps (fixed)


def inclusive_pairs(a, b):
    pairs = {(a, b), (9 - a, 9 - b)}
    for c in CURRENT_SETS[ZONE_CURRENT[a]]:
        for d in CURRENT_SETS[ZONE_CURRENT[b]]:
            pairs.add((c, d))
    return sorted(pairs)


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return float("nan")
    return sxy / math.sqrt(sxx * syy)


def run_cfg(seed, cfg=None, P=PARAMS):
    c = dict(DEFAULT)
    c.update(cfg or {})
    T, K, eps, kappa = P["T"], P["K"], P["eps"], P["kappa"]
    base = NG.MinimalBaseNumogram() if c["edges"] is None else make_base(c["edges"])
    system = NG.TensorBasedNumogramSystem(base=base, learning_rate=P["lr"], seed=seed)

    desire_rng = random.Random(seed * 7919 + 1)
    Wd = [[0.0] * N for _ in range(N)]
    Wp = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = novel = viable = novel_viable = same_as_prev = 0
    routed = returned = 0
    recent_pairs = deque(maxlen=WINDOW)
    archive = set()
    digest = hashlib.sha256()
    prev_key = None

    refrain = c["refrain"]
    Tm = [[0.0] * N for _ in range(N)] if refrain else None
    rho = refrain["rho"] if refrain else 0.0
    cap = refrain["cap"] if refrain else 0.0
    Sig = [1.0 / N] * N if c["residual"] else None
    arrivals = deque(maxlen=CHECK_EVERY)
    resid_r = []

    for _ in range(T):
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
            if refrain is None:
                nxt = system.transition(cur)["to"]
            else:
                Q = [[min(Tm[i][j], cap) for j in range(N)] for i in range(N)]
                Qt = torch.tensor(Q, dtype=torch.float32)
                probs, _fb = system.predict_transitions(cur, transition_tensor_override=system.transition_tensor + Qt)
                nxt = int(torch.multinomial(probs, 1, generator=system._torch_generator).item())
                system.update_transition_tensor(cur, nxt)
                system.update_zone_magnetism(cur, nxt)

            # diagnostics on routed steps
            routed += 1
            if (cur, nxt) in recent_pairs:
                returned += 1
            recent_pairs.append((cur, nxt))

            # processing record
            if c["record"] == "single":
                Wp[cur][nxt] += kappa
            elif c["record"] == "inclusive":
                ps = inclusive_pairs(cur, nxt)
                for (x, y) in ps:
                    Wp[x][y] += kappa / len(ps)
            elif c["record"] != "none":
                raise ValueError(c["record"])

            if refrain is not None:
                for i in range(N):
                    for j in range(N):
                        Tm[i][j] *= (1.0 - rho)
                Tm[cur][nxt] += 1.0

            if Sig is not None:
                Sig = [(1.0 - MU) * x for x in Sig]
                Sig[nxt] += MU
                arrivals.append(nxt)
                if routed % CHECK_EVERY == 0:
                    hist = [0.0] * N
                    for z in arrivals:
                        hist[z] += 1.0
                    resid_r.append(pearson(Sig, hist))

            item.append(nxt)
            cur = nxt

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

        if c["endorse"] == "pos":
            flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        elif c["endorse"] == "lack":
            flat = [1.0 / (Wt[i][j] + eps) for i in range(N) for j in range(N)]
        else:
            raise ValueError(c["endorse"])
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]

    valid_r = [r for r in resid_r if r == r]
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
        "resid_r": (sum(valid_r) / len(valid_r)) if valid_r else None,
        "resid_checkpoints": len(valid_r),
        "final_I": I,
    }


def density_edges(seed, d):
    """Processing base with round(100*d) cells on the full 10x10 grid, uniform weight 1.0.
    Every zone keeps at least one outgoing cell (one random cell per row is drawn first)."""
    rng = random.Random(seed * 6151 + int(round(d * 1000)))
    m = round(d * 100)
    cells = [(i, j) for i in range(N) for j in range(N)]
    chosen = {(i, rng.randrange(N)) for i in range(N)}
    rest = [cell for cell in cells if cell not in chosen]
    rng.shuffle(rest)
    chosen.update(rest[: m - len(chosen)])
    return [(i, j, 1.0) for i, j in sorted(chosen)]


def indegree_random_edges(seed):
    """Random processing base with the canonical in-degree of every zone. Sources are drawn
    uniformly (self-loops allowed), without repeated (i, j) pairs; rejected unless every zone
    has an outgoing gate. The canonical weights are permuted over the new positions."""
    canon = _orange_edges()
    rng = random.Random(seed * 499 + 17)
    indeg = [0] * N
    for _i, j, _w in canon:
        indeg[j] += 1
    weights = [w for _i, _j, w in canon]
    rng.shuffle(weights)
    while True:
        edges = sorted((i, j) for j in range(N) for i in rng.sample(range(N), indeg[j]))
        if len({i for i, _ in edges}) == N:
            break
    return [(i, j, w) for (i, j), w in zip(edges, weights)]


def cfg_for(name, seed):
    """The sealed arms, by register and label. Returns the cfg dict for run_cfg."""
    table = {
        # R8: positive-flow features
        "D+": {}, "D0": {"b1": 0.0}, "Dm": {"b1": -0.1}, "L": {"endorse": "lack"},
        # R9: density family
        "d020": {"edges": density_edges(seed, 0.2)}, "d040": {"edges": density_edges(seed, 0.4)},
        "d060": {"edges": density_edges(seed, 0.6)}, "d080": {"edges": density_edges(seed, 0.8)},
        "d100": {"edges": density_edges(seed, 1.0)},
        # R10: recording
        "none": {"record": "none"}, "single": {}, "incl": {"record": "inclusive"},
        # R11: refrain
        "canon": {}, "cap": {"refrain": {"rho": 0.01, "cap": 0.2}},
        "uncap": {"refrain": {"rho": 0.01, "cap": float("inf")}},
        # R12: residual subject
        "res_off": {}, "res_on": {"residual": True},
        # R13: in-degree control
        "C1": {}, "C5": {"edges": shuffled_edges(seed)}, "RI": {"edges": indegree_random_edges(seed)},
    }
    return table[name]
