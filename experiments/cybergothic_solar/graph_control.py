"""Constrained graph null for a ten-zone CyberGothic furnace control.

This module does not simulate organisms.  Its graph construction and structural
checks are deliberately separate from the archived ecological engine.
"""
from __future__ import annotations

import hashlib
import random
from collections import Counter

NODES = tuple(range(10))
WARP = frozenset((3, 6))
CANONICAL = frozenset(
    (source, target)
    for source, targets in {
        0: (0, 9), 1: (1, 2, 7, 8), 2: (3, 4, 5, 7),
        3: (3, 6), 4: (1, 5, 7), 5: (1, 4, 6),
        6: (3,), 7: (1, 2, 5, 8), 8: (1, 7, 9),
        9: (0, 1, 9),
    }.items() for target in targets
)


def degree_vector(edges):
    return (tuple(sum(a == z for a, _ in edges) for z in NODES),
            tuple(sum(b == z for _, b in edges) for z in NODES))


def escape_edges(edges):
    return frozenset((a, b) for a, b in edges if a in WARP and b not in WARP)


def validate(edges, exits):
    edges = frozenset(edges)
    assert len(edges) == len(CANONICAL) == 29
    assert all(a in NODES and b in NODES for a, b in edges)
    assert degree_vector(edges) == degree_vector(CANONICAL)
    assert {(a, b) for a, b in edges if a == b} == {
        (a, b) for a, b in CANONICAL if a == b}
    assert len(escape_edges(edges)) == exits
    return edges


def derived_seed(tag, seed):
    return int.from_bytes(hashlib.sha256(f"{tag}:{seed}".encode()).digest(), "big")


def closed_graph(seed, attempts=8192):
    """Run a fixed-length, reproducible edge-swap chain from the canonical graph.

    The resulting distribution is this particular finite chain, not a claim to
    sample uniformly from all degree-matched closed directed graphs.
    """
    rng = random.Random(derived_seed("closed-furnace-swap-v1", seed))
    edges = set(CANONICAL)
    accepted = 0
    for _ in range(attempts):
        options = sorted(e for e in edges if e[0] != e[1])
        (a, b), (c, d) = rng.sample(options, 2)
        if a == c or b == d or a == d or c == b:
            continue
        new = {(a, d), (c, b)}
        if len(new) != 2 or new & edges:
            continue
        if any(x in WARP and y not in WARP for x, y in new):
            continue
        edges.difference_update(((a, b), (c, d)))
        edges.update(new)
        accepted += 1
    result = validate(edges, 0)
    return result, {"attempts": attempts, "accepted": accepted,
                    "canonical_edges_replaced": len(CANONICAL - result)}


def open_graph(edges, seed):
    """Perform one degree-preserving swap creating exactly one Warp exit."""
    original = validate(edges, 0)
    options = []
    for a, b in sorted(original):
        if a not in WARP or b not in WARP or a == b:
            continue
        for c, d in sorted(original):
            if c in WARP or d in WARP or c == d:
                continue
            new = {(a, d), (c, b)}
            if len(new) == 2 and not new & original:
                candidate = (original - {(a, b), (c, d)}) | new
                validate(candidate, 1)
                options.append((a, b, c, d, candidate))
    if not options:
        raise ValueError("No legal one-swap opening exists for this graph")
    choice = random.Random(derived_seed("warp-opening-swap-v1", seed)).choice(options)
    return frozenset(choice[4]), {"candidate_swaps": len(options),
                                "removed": [[choice[0], choice[1]], [choice[2], choice[3]]],
                                "added": [[choice[0], choice[3]], [choice[2], choice[1]]]}


def as_adjacency(edges):
    return {a: tuple(sorted(b for x, b in edges if x == a)) for a in NODES}


def structural_audit(n=256, start=604000):
    samples = []
    for seed in range(start, start + n):
        closed, stats = closed_graph(seed)
        opened, opening = open_graph(closed, seed)
        assert len(closed - opened) == len(opened - closed) == 2
        samples.append((closed, stats, opening))
    counts = Counter(tuple(sorted(g)) for g, _, _ in samples)
    return {
        "tested_graphs": n, "distinct_closed_graphs": len(counts),
        "duplicate_draws": n-len(counts),
        "min_accepted_swaps": min(s["accepted"] for _, s, _ in samples),
        "max_accepted_swaps": max(s["accepted"] for _, s, _ in samples),
        "mean_accepted_swaps": sum(s["accepted"] for _, s, _ in samples) / n,
        "min_edges_replaced": min(s["canonical_edges_replaced"] for _, s, _ in samples),
        "max_edges_replaced": max(s["canonical_edges_replaced"] for _, s, _ in samples),
        "mean_edges_replaced": sum(s["canonical_edges_replaced"] for _, s, _ in samples) / n,
        "min_opening_candidates": min(o["candidate_swaps"] for _, _, o in samples),
        "max_opening_candidates": max(o["candidate_swaps"] for _, _, o in samples),
        "warning": "Finite chains started at the canonical graph; mixing and uniformity are not established.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(structural_audit(), indent=2, sort_keys=True))
