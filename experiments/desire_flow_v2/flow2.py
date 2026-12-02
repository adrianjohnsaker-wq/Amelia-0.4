"""Desire-as-positive-flow with Numogramic processing, v2.

Pinned source: experiments/desire_flow_v1/numogram_engine_compact_core.py,
byte-identical to commit 60bc57df (only _transition_probs and S are used).

Test: does Numogramic processing of desire's positive flow produce more novel,
viable amalgamations than the same flow without processing?

Desire (flow): a positive productive force that couples symbols and produces
amalgamations. It has no target, no zone, and no reference to the Numogram.
  * intensity I, event probability p = sigmoid(b0 + b1*I)
  * on each event:
      1. desire draws a raw amalgamation: a K-walk over its own coupling graph W
         (next symbol proportional to W[s][.] + eps);
      2. desire couples one pair (a, b), proportional to W + eps: W[a][b] += 1;
      3. I <- (1-lam)*I + gam
  * Desire's stream (events, walks, couplings) is identical across processing
    conditions, so flow, and the coupling graph W, are identical across them.

Processing (Numogram): transforms each raw amalgamation, changing content only.
  * 'none'      flow alone: output = raw walk
  * 'numogram'  output starts at raw[0]; each next symbol j from cur is drawn
                with weight kernel[cur][j] * (W[cur][j] + eps), where kernel is the
                engine's own transition function over S. The topology reroutes the
                flow's couplings; it does not replace them.
  * 'shuffled'  as 'numogram', with S's off-diagonal weights permuted
  * 'random'    as 'numogram', with the kernel replaced by a fixed random matrix
                (uniform(0,1) entries, drawn once per run): same coupling structure,
                no Numogram topology

Viability (flow-internal, option 1): an amalgamation is viable if every adjacent
pair (a -> b) has W[a][b] > 0 at the time of production, i.e. desire itself has
coupled that pair. The reference is desire's coupling graph, not the Numogram.

Novel: the output tuple has not been produced earlier in this run.
Novel viable amalgamations are the output.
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
    K, eps = P["K"], P["eps"]
    eng = NumogramEngine(seed)
    if proc == "shuffled":
        eng.S = shuffled_S(eng.S, random.Random(seed * 104729 + 3))

    desire_rng = random.Random(seed * 7919 + 1)      # shared across processing conditions
    proc_rng = random.Random(seed * 31337 + 5)       # used only by processing

    W = [[0.0] * N for _ in range(N)]
    R = [[proc_rng.random() for _ in range(N)] for _ in range(N)]  # used only by 'random'
    I = 0.0
    events = novel = viable = novel_viable = 0
    archive = set()

    for _ in range(P["T"] if desire_on else 0):
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = desire_rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1

        # 1. raw amalgamation from desire's own coupling graph (always drawn)
        s = desire_rng.randrange(N)
        raw = [s]
        for _k in range(K - 1):
            weights = [W[s][j] + eps for j in range(N)]
            s = choose(desire_rng, weights)
            raw.append(s)

        # 2. processing (changes content only)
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
                weights = [kern[j] * (W[cur][j] + eps) for j in range(N)]
                cur = choose(proc_rng, weights)
                item.append(cur)

        # 3. viability against desire's coupling graph, before this event's coupling
        is_viable = all(W[a][b] > 0 for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)

        # 4. desire couples one pair, proportional to W + eps
        flat = [W[i][j] + eps for i in range(N) for j in range(N)]
        idx = choose(desire_rng, flat)
        a, b = divmod(idx, N)
        W[a][b] += 1.0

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
        "final_I": I,
    }


if __name__ == "__main__":
    for desire_on in (True, False):
        for proc in ("none", "numogram", "shuffled", "random"):
            r = run(9100, desire_on, proc)
            print("desire" if desire_on else "off", proc, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("events", "viable", "novel", "novel_viable", "novel_viable_per_event", "distinct_outputs")})
