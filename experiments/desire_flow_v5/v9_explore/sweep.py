"""Exploratory sweep (not a registration): flow_v9 over tau, w and leak on one unregistered seed, with per-step
logs compressed to the scratchpad and a summary table in v9_explore/summary.json."""
import collections
import gzip
import json
import math
import os
import sys

from flow_v9 import run9
from diag_v8 import minimal_period

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 17700
SCR = os.environ.get("SCRATCH", "/tmp")
TAUS = [0.0, 0.05, 0.2, 0.5]
WS = [1.0, 0.0]
LEAKS = [0.0, 0.05]


def entropy(counts):
    tot = sum(counts.values())
    return -sum((c / tot) * math.log(c / tot) for c in counts.values() if c > 0)


def summarise(r):
    log = r["log"]
    n = len(log)
    kinds = collections.Counter(x["kind"] for x in log)
    gates = collections.Counter(x["gate"] for x in log)
    zones = collections.Counter(x["tgt"] for x in log)
    cross_idx = [x["step"] for x in log if x["kind"] == "cross"]
    gaps = [b - a for a, b in zip(cross_idx[:-1], cross_idx[1:])]
    phi = [x["phi"] for x in log]
    cls = collections.Counter(x["cls"] for x in log)
    wd_rows = [sum(row) for row in r["Wd"]]
    top_share = max((max(row) / sum(row)) for row in r["Wd"] if sum(row) > 0)
    tail = r["zone_seq"][-2000:]
    return {
        "tau": r["tau"], "w": r["w"], "leak": r["leak"],
        "events": r["events"], "viable_per_event": r["viable"] / r["events"],
        "novel_viable_per_event": r["novel_viable"] / r["events"], "distinct_outputs": r["distinct_outputs"],
        "dwell_frac": kinds["dwell"] / n, "cross_frac": kinds["cross"] / n,
        "cross_per_event": kinds["cross"] / r["events"],
        "mean_gap_between_cross": (sum(gaps) / len(gaps)) if gaps else None,
        "gate_entropy": entropy(gates), "zone_entropy": entropy(zones),
        "phi_first": phi[0], "phi_last": phi[-1], "phi_mean": sum(phi) / n,
        "perm_at_bounds_end": None,
        "tail_period": minimal_period(tail, max_p=200),
        "class_shares": {k: v / n for k, v in sorted(cls.items())},
        "Wd_top_row_share": top_share,
    }


def main():
    rows = []
    for tau in TAUS:
        for w in WS:
            for leak in LEAKS:
                r = run9(SEED, tau=tau, w=w, leak=leak, logging=True)
                s = summarise(r)
                rows.append(s)
                name = f"tau{tau}_w{w}_leak{leak}_seed{SEED}.jsonl.gz"
                with gzip.open(os.path.join(SCR, name), "wt") as f:
                    for x in r["log"]:
                        f.write(json.dumps(x) + "\n")
                print(f"tau={tau:<5} w={w:<3} leak={leak:<5} dwell={s['dwell_frac']:.3f} "
                      f"cross/ev={s['cross_per_event']:.3f} gap={s['mean_gap_between_cross']} "
                      f"novel_viable/ev={s['novel_viable_per_event']:.5f} distinct={s['distinct_outputs']} "
                      f"zoneH={s['zone_entropy']:.3f} gateH={s['gate_entropy']:.3f} "
                      f"phi {s['phi_first']:.2f}->{s['phi_last']:.2f} tail_period={s['tail_period']} "
                      f"topW={s['Wd_top_row_share']:.3f}", flush=True)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary.json"), "w") as f:
        json.dump(rows, f, indent=1)
    print("written summary.json")


if __name__ == "__main__":
    main()
