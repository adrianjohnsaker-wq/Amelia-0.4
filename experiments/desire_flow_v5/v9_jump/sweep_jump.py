"""Exploratory sweep, EXTENSION C (non-gated jump out of Warp). Not a registration; unregistered seeds.
Greedy and softmax, jump rates 0 (baseline) to 0.3, seeds 17700-17705."""
import json
import math
import os
import statistics
import sys

from flow_v9 import run9

SEEDS = list(range(17700, 17706))
TAUS = [0.0, 0.5]
JUMPS = [0.0, 0.02, 0.1, 0.3]


def entropy(seq):
    n = len(seq)
    counts = {}
    for z in seq:
        counts[z] = counts.get(z, 0) + 1
    return -sum((c / n) * math.log(c / n) for c in counts.values())


def main():
    out = []
    for tau in TAUS:
        for j in JUMPS:
            rows = []
            for seed in SEEDS:
                r = run9(seed, tau=tau, w=1.0, leak=0.0, jump=j)
                seq = r["zone_seq"]
                rows.append({
                    "seed": seed,
                    "share_warp": sum(z in (3, 6) for z in seq) / len(seq),
                    "zone_entropy": entropy(seq),
                    "distinct": r["distinct_outputs"],
                    "viable_per_event": r["viable"] / r["events"],
                    "novel_viable_per_event": r["novel_viable"] / r["events"],
                    "jumps_per_event": r["jumps"] / r["events"],
                })
            agg = {k: statistics.fmean(x[k] for x in rows) for k in rows[0] if k != "seed"}
            agg.update({"tau": tau, "jump": j, "n_seeds": len(rows)})
            out.append(agg)
            print(f"tau={tau:<4} j={j:<5} warp={agg['share_warp']:.3f} zoneH={agg['zone_entropy']:.3f} "
                  f"distinct={agg['distinct']:.1f} viable/ev={agg['viable_per_event']:.3f} "
                  f"novel_viable/ev={agg['novel_viable_per_event']:.5f} jumps/ev={agg['jumps_per_event']:.3f}",
                  flush=True)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary_jump.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("written summary_jump.json")


if __name__ == "__main__":
    main()
