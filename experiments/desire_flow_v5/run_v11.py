"""Runner for Registers 31 and 32 (SPEC_v11_NUMOGRAM_TEST.md). Usage: python3 -u run_v11.py REG START END OUT.jsonl
One row per (seed, arm). Every arm runs the jump extension (rate 0.1, scope warp)."""
import collections
import json
import sys
from itertools import combinations

from flow_v9 import run9
from rewire import rewire_gates
from FullNumogram import FULL_NUMOGRAM_GATES, region_of

SYZYGY = {frozenset(p) for p in [(0, 9), (1, 8), (2, 7), (3, 6), (4, 5)]}
ARMS = {
    "31": [("CANON", None, True), ("REWIRE", "rewire", True)],
    "32": [("CANON", None, True), ("NOTRANSFER", None, False)],
}


def closed_sets(gates):
    """Minimal non-empty sets of zones with no gate leaving them (in this arm's graph)."""
    out = collections.defaultdict(set)
    for g in gates:
        if int(g["source"]) != int(g["target"]):
            out[int(g["source"])].add(int(g["target"]))
    found = []
    for r in range(1, 11):
        for C in combinations(range(10), r):
            Cs = set(C)
            if all(out[z] <= Cs for z in Cs) and all(out[z] for z in Cs):
                found.append(Cs)
    minimal = [C for C in found if not any(D < C for D in found)]
    return minimal


def warp_is_closed(gates):
    """True when no gate leaves the pair {3, 6} (the canonical Warp class is closed)."""
    out = collections.defaultdict(set)
    for g in gates:
        if int(g["source"]) != int(g["target"]):
            out[int(g["source"])].add(int(g["target"]))
    return bool(out[3] or out[6]) and out[3] <= {3, 6} and out[6] <= {3, 6}


def step_summary(steps, zone_steps):
    n = len(steps)
    if n == 0:
        return {}
    kinds = collections.Counter(x["kind"] for x in steps)
    classes = collections.Counter(x["cls"] for x in steps)
    regions = collections.Counter(region_of(x["tgt"]) for x in steps)
    cross = [x for x in steps if x["kind"] == "cross" and x["span"] is not None]
    syz = sum(1 for x in cross if frozenset(x["span"]) in SYZYGY)
    return {
        "steps": n,
        "kind": {k: kinds[k] / n for k in ("cross", "dwell", "jump", "no_option")},
        "class": {k: classes[k] / n for k in ("chronodemon", "amphidemon", "xenodemon", "dwell", "jump")},
        "region": {k: regions[k] / n for k in ("Plex", "Warp", "Time-Circuit")},
        "syzygy_share_of_cross": (syz / len(cross)) if cross else None,
    }


def main():
    reg, start, end, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    with open(out, "a") as f:
        for seed in range(start, end):
            for cell, gate_mode, transfer in ARMS[reg]:
                gates = None
                accepted = None
                if gate_mode == "rewire":
                    gates, accepted = rewire_gates(seed)
                r = run9(seed, tau=0.0, w=1.0, leak=0.0, logging=True, jump=0.1, jump_scope="warp",
                         gates=gates, transfer=transfer, record_events=True)
                log = r["log"]
                ev = r["events_rec"]
                nv_idx = [i for i, (_k, v, nov) in enumerate(ev) if v and nov]
                nv_steps = [log[4 * i + j] for i in nv_idx for j in range(4)]
                all_steps = log
                graph = FULL_NUMOGRAM_GATES if gates is None else gates
                row = {
                    "seed": seed, "register": int(reg), "cell": cell,
                    "events": r["events"],
                    "viable_per_event": r["viable"] / r["events"],
                    "novel_viable_per_event": r["novel_viable"] / r["events"],
                    "novel_viable": r["novel_viable"], "distinct_outputs": r["distinct_outputs"],
                    "jumps_per_event": r["jumps"] / r["events"],
                    "novel_viable_events": len(nv_idx),
                    "nv_steps": step_summary(nv_steps, None),
                    "all_steps": step_summary(all_steps, None),
                    "closed_sets": [sorted(C) for C in closed_sets(graph)],
                    "warp_closed": warp_is_closed(graph),
                    "rewire_accepted_swaps": accepted,
                    "seq_digest": r["seq_digest"],
                }
                f.write(json.dumps(row, sort_keys=True) + "\n")
                f.flush()


if __name__ == "__main__":
    main()
