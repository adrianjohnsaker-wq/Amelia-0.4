"""Degree-preserving rewiring of the 29 canonical gates (topology null for Register 31).

Double-edge swaps on the non-loop gates: (a->b, c->d) becomes (a->d, c->b), accepted only if no self-loop is created
and no duplicate edge appears. Self-loops (dwells) are kept. Each gate keeps its own flux, permeability and
resistance (the attributes stay with the gate slot); only its endpoints change. Out-degree and in-degree per zone
are preserved exactly. Deterministic per seed.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flow_v8 import Substrate  # noqa: F401  (sets sys.path for the runtime)
from FullNumogram import FULL_NUMOGRAM_GATES  # noqa: E402


def degrees(gates):
    out = [0] * 10
    inn = [0] * 10
    for g in gates:
        out[int(g["source"])] += 1
        inn[int(g["target"])] += 1
    return out, inn


def rewire_gates(seed, attempts=4000):
    rng = random.Random(seed * 1000033 + 7)
    gates = [dict(g) for g in FULL_NUMOGRAM_GATES]
    idx = [i for i, g in enumerate(gates) if int(g["source"]) != int(g["target"])]
    base_out, base_in = degrees(gates)
    accepted = 0
    for _ in range(attempts):
        x, y = rng.sample(idx, 2)
        a, b = int(gates[x]["source"]), int(gates[x]["target"])
        c, d = int(gates[y]["source"]), int(gates[y]["target"])
        if a == d or c == b:
            continue
        existing = {(int(g["source"]), int(g["target"])) for g in gates}
        if (a, d) in existing or (c, b) in existing:
            continue
        gates[x]["target"] = d
        gates[y]["target"] = b
        gates[x]["id"] = f"rw-{x}"
        gates[y]["id"] = f"rw-{y}"
        accepted += 1
    out, inn = degrees(gates)
    assert out == base_out and inn == base_in, "degree sequence not preserved"
    return gates, accepted


if __name__ == "__main__":
    g, acc = rewire_gates(18410)
    print("accepted swaps", acc, "gates", len(g), "self-loops", sum(int(x["source"]) == int(x["target"]) for x in g))
    print(sorted((int(x["source"]), int(x["target"])) for x in g if int(x["source"]) != int(x["target"])))
