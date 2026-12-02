"""Desire-as-creative-flow simulation, v1.

Pinned source: numogram_engine_compact_core.py, byte-identical to commit 60bc57df.
Only NumogramEngine._transition_probs and NumogramEngine.S are used from it.

Constructs (grounding in the repository at 60bc57df):
  * Numogram process: zone transitions from NumogramEngine._transition_probs
    (syzygy matrix S, parity term, softmax). Control 'uniform' replaces the kernel
    with a uniform distribution over the 10 zones. Control 'shuffled' keeps the
    formula but permutes the off-diagonal weights of S (same multiset, symmetry kept).
  * Desire affinity per zone: 0.4 + 0.05*zone (numogram_engine_compact_core.py,
    profile(), key "desire").
  * Desire as flow: the emission probability is a sigmoid of an accumulating flow F,
    which is raised by novelty produced (F <- (1-lam)*F + gam*novel). Novelty feeding
    the flow follows becoming_trajectory_engine.py's "creative surge through novelty".
    With desire off, the emission probability is constant and F is not used.
  * Creative output (originality): an emitted concept is the last K zone states.
    It is NOVEL if this run has not produced it before, and COHERENT if its
    log-probability under the reference grammar (the unshuffled engine kernel, fixed)
    is at or above the median over all 10^K zone sequences. CREATIVE = novel AND coherent.
    Novelty alone is maximised by a structureless process, so it is reported only as a
    diagnostic; the registered output is CREATIVE. Desire's flow is fed by CREATIVE output.
    The coherence leg is internal to the Numogram grammar; see the registration's limits.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from numogram_engine_compact_core import NumogramEngine  # noqa: E402

PARAMS = {
    "T": 20000,        # steps per run
    "E_match": 4000,   # emissions used for the matched-count yield
    "K": 4,            # concept length in zones
    "b0": 0.0,         # emission intercept
    "b1": 0.5,         # flow weight
    "b2": 4.0,         # zone-desire weight
    "lam": 0.01,       # flow decay
    "gam": 0.2,        # flow gain per novel concept
    "z0": 7,           # initial zone (repo default)
}


def desire_affinity(zone):
    return 0.4 + 0.05 * zone  # numogram_engine_compact_core.py profile()


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def shuffled_S(S, rng):
    """Permute off-diagonal upper-triangle weights; keep symmetry, diagonal, multiset."""
    pos = [(i, j) for i in range(10) for j in range(i + 1, 10)]
    vals = [S[i][j] for i, j in pos]
    rng.shuffle(vals)
    out = [[0.0] * 10 for _ in range(10)]
    for i in range(10):
        out[i][i] = S[i][i]
    for (i, j), v in zip(pos, vals):
        out[i][j] = out[j][i] = v
    return out


def reference_grammar():
    """Fixed reference: unshuffled engine kernel, zone-0-start-independent coherence."""
    ref = NumogramEngine(0)
    M = [ref._transition_probs(i) for i in range(10)]
    return M


def coherence_table(M, K):
    import itertools
    seqs = list(itertools.product(range(10), repeat=K))
    coh = {}
    for s in seqs:
        c = 1.0
        for a, b in zip(s[:-1], s[1:]):
            c *= M[a][b]
        coh[s] = c
    vals = sorted(coh.values())
    median = vals[len(vals) // 2]
    return {s: (c >= median) for s, c in coh.items()}


_M = reference_grammar()
_COHERENT = coherence_table(_M, PARAMS["K"])


def run(seed, desire_on, mode, P=PARAMS):
    """mode in {'engine', 'uniform', 'shuffled'}. Returns a dict of outcomes."""
    assert mode in ("engine", "uniform", "shuffled")
    eng = NumogramEngine(seed)
    eng.zone = P["z0"]
    if mode == "shuffled":
        eng.S = shuffled_S(eng.S, random.Random(seed * 104729 + 3))
    pol = random.Random(seed * 7919 + 1)  # policy stream: zone draws and emissions

    zone = P["z0"]
    hist = []
    F = 0.0
    archive = set()
    flags = []          # per emission: 1 if CREATIVE (novel and coherent)
    novel_flags = []    # per emission: 1 if novel (diagnostic)
    for t in range(P["T"]):
        if mode == "uniform":
            probs = [0.1] * 10
        else:
            probs = eng._transition_probs(zone)  # repo's own transition function
        r = pol.random()
        acc = 0.0
        nxt = zone
        for j, p in enumerate(probs):
            acc += p
            if r <= acc:
                nxt = j
                break
        zone = nxt
        hist.append(zone)

        if desire_on:
            p_emit = sigmoid(P["b0"] + P["b1"] * F + P["b2"] * (desire_affinity(zone) - 0.6))
        else:
            p_emit = sigmoid(P["b0"])
        emit = pol.random() < p_emit
        creative = 0
        if emit and len(hist) >= P["K"]:
            concept = tuple(hist[-P["K"]:])
            is_novel = concept not in archive
            archive.add(concept)
            creative = 1 if (is_novel and _COHERENT[concept]) else 0
            flags.append(creative)
            novel_flags.append(1 if is_novel else 0)
        if desire_on:
            F = (1.0 - P["lam"]) * F + P["gam"] * creative

    n_emit = len(flags)
    n_creative = sum(flags)
    n_novel = sum(novel_flags)
    E = P["E_match"]
    ok = n_emit >= E
    return {
        "seed": seed, "desire": int(desire_on), "mode": mode,
        "emissions": n_emit,
        "creative": n_creative,
        "novel": n_novel,
        "emit_rate_per_1k": 1000.0 * n_emit / P["T"],
        "creative_rate_per_1k": 1000.0 * n_creative / P["T"],   # PRIMARY output: creative per 1k steps
        "yield_matched": (sum(flags[:E]) / E) if ok else None,   # PRIMARY originality: creative per emission, first E
        "novel_yield_matched": (sum(novel_flags[:E]) / E) if ok else None,  # diagnostic
        "distinct_concepts": len(archive),
        "final_F": F,
    }


if __name__ == "__main__":
    for mode in ("engine", "uniform", "shuffled"):
        for d in (False, True):
            r = run(9000, d, mode)
            print(mode, "desire" if d else "off", {k: (round(r[k],4) if isinstance(r[k],float) else r[k]) for k in ("emissions", "creative", "novel", "yield_matched", "novel_yield_matched", "creative_rate_per_1k")})
