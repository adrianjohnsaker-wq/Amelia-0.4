"""Desire as positive flow; Numogram CREATES couplings. v3.

Pinned source: experiments/desire_flow_v1/numogram_engine_compact_core.py (= commit 60bc57df).
Only NumogramEngine._transition_probs and S are used.

Desire (flow): intensity I; event probability sigmoid(b0 + b1*I); on each event
  1. raw amalgamation: K-walk over the total coupling graph W_t = W_d + W_p,
     next symbol proportional to W_t[s][.] + eps;
  2. desire couples one pair ~ (W_t + eps): W_d[a][b] += 1  (desire-endorsed coupling);
  3. I <- (1-lam) I + gam.
Event timing and intensity depend on desire's stream only, so they are identical across
processing conditions.

Processing (Numogram creates couplings): for each event, the output starts at the raw
amalgamation's first symbol, and each next symbol is drawn from the processing kernel
alone (no weighting by desire's couplings). Every routed transition a -> b is written
as a Numogram coupling: W_p[a][b] += kappa. Processing can therefore open paths desire
has not produced; those paths feed back into desire's walks through W_t.
  * 'numogram' : kernel = engine's _transition_probs over S
  * 'shuffled' : as 'numogram', S's off-diagonal weights permuted (symmetry kept)
  * 'random'   : kernel = fixed random matrix (uniform(0,1) entries, drawn once per run)
  * 'none'     : flow alone; output = raw amalgamation; W_p stays empty

Viability (flow-internal, revisited): an output is viable if every adjacent pair a -> b
has W_d[a][b] > 0, i.e. desire has endorsed it. Numogram-created couplings count only
once desire endorses them. The reference is never written by processing alone.

Novel: the output tuple has not been produced earlier in the run.
Output: novel viable amalgamations.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "desire_flow_v1"))
from numogram_engine_compact_core import NumogramEngine  # noqa: E402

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


def shuffled_S(S, rng):
    pos = [(i, j) for i in range(N) for j in range(i + 1, N)]
    vals = [S[i][j] for i, j in pos]
    rng.shuffle(vals)
    out = [[0.0] * N for _ in range(N)]
    for i in range(N):
        out[i][i] = S[i][i]
    for (i, j), v in zip(pos, vals):
        out[i][j] = out[j][i] = v
    return out


def run(seed, desire_on, proc, P=PARAMS):
    assert proc in ("none", "numogram", "shuffled", "random")
    K, eps, kappa = P["K"], P["eps"], P["kappa"]
    eng = NumogramEngine(seed)
    if proc == "shuffled":
        eng.S = shuffled_S(eng.S, random.Random(seed * 104729 + 3))

    desire_rng = random.Random(seed * 7919 + 1)
    proc_rng = random.Random(seed * 31337 + 5)
    R = [[proc_rng.random() for _ in range(N)] for _ in range(N)]

    Wd = [[0.0] * N for _ in range(N)]   # desire-endorsed couplings
    Wp = [[0.0] * N for _ in range(N)]   # Numogram-created couplings
    I = 0.0
    events = novel = viable = novel_viable = 0
    routed = routed_endorsed = 0
    archive = set()

    for _ in range(P["T"] if desire_on else 0):
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = desire_rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1
        Wt = [[Wd[i][j] + Wp[i][j] for j in range(N)] for i in range(N)]

        # 1. raw amalgamation over the total coupling graph (always drawn)
        s = desire_rng.randrange(N)
        raw = [s]
        for _k in range(K - 1):
            s = choose(desire_rng, [Wt[s][j] + eps for j in range(N)])
            raw.append(s)

        # 2. output
        if proc == "none":
            item = raw
        else:
            item = [raw[0]]
            cur = raw[0]
            for _k in range(K - 1):
                if proc in ("numogram", "shuffled"):
                    kern = eng._transition_probs(cur)
                else:
                    kern = R[cur]
                nxt = choose(proc_rng, kern)
                # the Numogram creates this coupling
                Wp[cur][nxt] += kappa
                routed += 1
                routed_endorsed += int(Wd[cur][nxt] > 0)
                item.append(nxt)
                cur = nxt

        # 3. viability: every adjacent pair endorsed by desire
        is_viable = all(Wd[a][b] > 0 for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)

        # 4. desire endorses one pair ~ (W_t + eps)
        flat = [Wt[i][j] + eps for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0

        # 5. intensity grows with productivity
        I += P["gam"]

    return {
        "seed": seed,
        "desire": int(desire_on),
        "proc": proc,
        "events": events,
        "events_per_1k": 1000.0 * events / P["T"],
        "viable": viable,
        "novel": novel,
        "novel_viable": novel_viable,
        "novel_viable_per_event": (novel_viable / events) if events else None,
        "novel_per_event": (novel / events) if events else None,
        "viable_per_event": (viable / events) if events else None,
        "novel_viable_per_1k": 1000.0 * novel_viable / P["T"],
        "distinct_outputs": len(archive),
        "numogram_edges": sum(1 for i in range(N) for j in range(N) if Wp[i][j] > 0),
        "desire_edges": sum(1 for i in range(N) for j in range(N) if Wd[i][j] > 0),
        "routed": routed,
        "routed_endorsed_frac": (routed_endorsed / routed) if routed else None,
        "final_I": I,
    }


if __name__ == "__main__":
    for desire_on in (True, False):
        for proc in ("none", "numogram", "shuffled", "random"):
            r = run(9140, desire_on, proc)
            print("desire" if desire_on else "off", proc,
                  {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()
                   if k in ("events", "viable", "novel", "novel_viable", "novel_viable_per_event",
                            "distinct_outputs", "numogram_edges", "desire_edges", "routed_endorsed_frac")})
