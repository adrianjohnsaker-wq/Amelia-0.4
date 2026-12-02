"""Closed-furnace degree-preserving random wirings of the 29-gate Numogram.

The control named as the next experiment in "Silent code protects" (section
4.5 / 5.4): a random wiring that keeps the furnace (the Warp {3, 6}) closed.

Construction
  * Start from the 29 directed gates of FullNumogram.FULL_NUMOGRAM_GATES.
  * Keep fixed: the four self-loops (0,0) (1,1) (3,3) (9,9), and the Warp's
    internal non-loop gates (3,6) and (6,3). The Warp has no other outgoing
    gate, so those two are forced once the loops are fixed; keeping them
    makes the Warp closed by construction.
  * Rewire the remaining 23 non-loop gates by directed double-edge swaps:
    (a->b),(c->d) becomes (a->d),(c->b). A swap is rejected if it creates a
    self-loop, a duplicate gate, or touches a fixed gate.
  * Every swap preserves each zone's in-degree and out-degree, and no free
    gate has a Warp source, so no swap can open the Warp.

This differs from WIRING-1 stage 2 (which rewired 25 non-loop gates, opening
the Warp in 1,022 of 1,024 graphs) only in that the Warp stays closed.

Seeds default to the LIFETIME-6 cohort (92000001..92001024) so the output can
be paired by seed. Whether the cohort is reused is a registration decision.

Usage:  python3 make_closed_furnace_wirings.py [--seeds N] [--swaps K]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from pathlib import Path
from typing import List, Tuple

REPO = Path(__file__).resolve().parents[2]
FIRST_SEED = 92000001
DEFAULT_SEEDS = 1024
DEFAULT_SWAPS = 2000
WARP = frozenset({3, 6})

Edge = Tuple[int, int]


def load_numogram() -> List[Tuple[Edge, dict]]:
    spec = importlib.util.spec_from_file_location("FullNumogram", REPO / "FullNumogram.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    gates = mod.FULL_NUMOGRAM_GATES
    if len(gates) != 29:
        raise RuntimeError("expected 29 gates, got %d" % len(gates))
    return [((int(g["source"]), int(g["target"])), {k: g[k] for k in ("flux", "permeability", "resistance")}) for g in gates]


def split_fixed_free(gates: List[Tuple[Edge, dict]]):
    fixed, free = [], []
    for (a, b), attrs in gates:
        is_loop = a == b
        warp_internal = a in WARP and b in WARP and not is_loop
        (fixed if (is_loop or warp_internal) else free).append(((a, b), attrs))
    return fixed, free


def closed_furnace_wiring(gates, seed: int, swaps: int = DEFAULT_SWAPS) -> List[Tuple[Edge, dict]]:
    """Return one degree-preserving wiring with the Warp closed.

    Attributes (flux, permeability, resistance) stay with the gate slot, not
    with its endpoints. The engine's convention for attributes under rewiring
    is not known from this repository, so this is a stated assumption.
    """
    fixed, free = split_fixed_free(gates)
    rng = random.Random(seed)
    slots = [list(e) for e, _ in free]
    attrs = [a for _, a in free]
    fixed_set = {e for e, _ in fixed}
    present = {tuple(s) for s in slots} | fixed_set
    n = len(slots)
    accepted = 0
    attempts = 0
    while accepted < swaps and attempts < swaps * 200:
        attempts += 1
        i, j = rng.randrange(n), rng.randrange(n)
        if i == j:
            continue
        (a, b), (c, d) = slots[i], slots[j]
        new1, new2 = (a, d), (c, b)
        if a == d or c == b:            # would create a self-loop
            continue
        if new1 in present or new2 in present or new1 == new2:
            continue
        present.discard((a, b))
        present.discard((c, d))
        present.add(new1)
        present.add(new2)
        slots[i], slots[j] = [a, d], [c, b]
        accepted += 1
    out = [(tuple(s), a) for s, a in zip(slots, attrs)] + fixed
    return out


def check_wiring(gates_in, wiring) -> dict:
    """Raise AssertionError unless the wiring satisfies every constraint."""
    orig = [e for e, _ in gates_in]
    new = [e for e, _ in wiring]
    assert len(new) == len(orig) == 29, "gate count changed"
    assert len(set(new)) == 29, "duplicate gate"
    assert all(a != b or (a, b) in {(0, 0), (1, 1), (3, 3), (9, 9)} for a, b in new), "unexpected self-loop"
    out_o = [0] * 10; in_o = [0] * 10; out_n = [0] * 10; in_n = [0] * 10
    for a, b in orig:
        out_o[a] += 1; in_o[b] += 1
    for a, b in new:
        out_n[a] += 1; in_n[b] += 1
    assert out_o == out_n, "out-degree changed"
    assert in_o == in_n, "in-degree changed"
    for a, b in new:
        if a in WARP:
            assert b in WARP, "gate leaves the Warp: %s" % ((a, b),)
    for loop in [(0, 0), (1, 1), (3, 3), (9, 9)]:
        assert loop in new, "loop missing"
    warp_exits = sum(1 for a, b in new if a in WARP and b not in WARP)
    return {"warp_exits": warp_exits, "warp_internal": sorted(e for e in new if e[0] in WARP and e[1] in WARP)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=DEFAULT_SEEDS)
    ap.add_argument("--swaps", type=int, default=DEFAULT_SWAPS)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "wirings_closed_furnace.json")
    args = ap.parse_args()

    gates = load_numogram()
    base_edges = [e for e, _ in gates]
    records = []
    identical = 0
    seen = set()
    for k in range(args.seeds):
        seed = FIRST_SEED + k
        w = closed_furnace_wiring(gates, seed, swaps=args.swaps)
        info = check_wiring(gates, w)
        edges = [e for e, _ in w]
        if sorted(edges) == sorted(base_edges):
            identical += 1
        seen.add(tuple(sorted(edges)))
        records.append({"seed": seed, "edges": [list(e) for e in edges], "warp_exits": info["warp_exits"]})

    summary = {
        "seeds": args.seeds,
        "first_seed": FIRST_SEED,
        "swaps_target": args.swaps,
        "warp_exits_max": max(r["warp_exits"] for r in records),
        "graphs_identical_to_numogram": identical,
        "distinct_wirings": len(seen),
        "python": sys.version.split()[0],
    }
    args.out.write_text(json.dumps({"summary": summary, "wirings": records}, indent=None))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
