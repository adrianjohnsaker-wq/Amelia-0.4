"""Runner for Registers 29 and 30 (SPEC_v10_JUMP.md). Usage: python3 -u run_v10.py REG START END OUT.jsonl
One row per (seed, arm), appended to OUT. Each row carries the measures of SPEC_v10 section 4."""
import collections
import json
import math
import sys

from flow_v9 import run9

ARMS = {
    "29": [("NOJUMP", 0.0, "warp"), ("JUMP_WARP", 0.1, "warp")],
    "30": [("JUMP_WARP", 0.1, "warp"), ("JUMP_ANY", 0.1, "any")],
}


def measures(r):
    log = r["log"]
    n = len(log)
    events = r["events"]
    kinds = collections.Counter(x["kind"] for x in log)
    classes = collections.Counter(x["cls"] for x in log)
    zones = collections.Counter(x["tgt"] for x in log)
    zone_entropy = -sum((c / n) * math.log(c / n) for c in zones.values())
    demon_seqs = set()
    for i in range(0, n, 4):
        demon_seqs.add(tuple(x["demon"] for x in log[i:i + 4]))
    wd_rows = [sum(row) for row in r["Wd"]]
    top_share = max((max(row) / sum(row)) for row in r["Wd"] if sum(row) > 0) if any(wd_rows) else 0.0
    warp = sum(z in (3, 6) for z in r["zone_seq"]) / n
    return {
        "events": events,
        "viable": r["viable"], "novel_viable": r["novel_viable"],
        "viable_per_event": r["viable"] / events, "novel_viable_per_event": r["novel_viable"] / events,
        "distinct_outputs": r["distinct_outputs"], "distinct_demon_sequences": len(demon_seqs),
        "warp_share": warp, "zone_entropy": zone_entropy,
        "jumps": r["jumps"], "jumps_per_event": r["jumps"] / events,
        "kind_shares": {k: kinds[k] / n for k in ("cross", "dwell", "jump", "no_option")},
        "class_shares": {k: classes[k] / n for k in ("chronodemon", "amphidemon", "xenodemon", "dwell", "jump")},
        "wd_top_row_share": top_share, "steps": n,
        "seq_digest": r["seq_digest"],
    }


def main():
    reg, start, end, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    with open(out, "a") as f:
        for seed in range(start, end):
            for cell, j, scope in ARMS[reg]:
                r = run9(seed, tau=0.0, w=1.0, leak=0.0, logging=True, jump=j, jump_scope=scope)
                row = {"seed": seed, "register": int(reg), "cell": cell, "jump": j, "jump_scope": scope}
                row.update(measures(r))
                f.write(json.dumps(row, sort_keys=True) + "\n")
                f.flush()


if __name__ == "__main__":
    main()
