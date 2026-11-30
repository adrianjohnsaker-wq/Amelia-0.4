#!/usr/bin/env python3
"""The reference readers: the ones that see the partner's zones (the symbols). A separate process, sealed with the blind decoder before the reveal.

It gives the ceiling for any reader of the symbols (the same stance filter fed the zones exactly), the habit baseline (the contraction of the partner's own
repetitions) and the uniform baseline. It never sees a stance, a seed or a hash. Python 3.8 compatible."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402


def main():
    incoming = json.load(sys.stdin)
    cal = incoming["calibration"]
    ref = G.Reference(float(cal["kappa_b"]), float(cal["kappa_a"]))
    out = []
    r = lambda rows: [[round(v, 9) for v in row] for row in rows]
    for t in incoming["trials"]:
        sym = [int(x) for x in t["symbols"]]
        pred, trace = G.read_episode(t["events"], ref, float(cal["delta"]), float(cal["hazard"]), bool(cal["reseat"]), "symbols", sym)
        pb, _ = G.read_episode(t["events"], ref, float(cal["delta"]), 0.0, bool(cal["reseat"]), "symbols", sym, 3)
        out.append({"predictive_symbols_blind": r(pb), "case_id": t["case_id"], "condition": t["condition"], "stance_symbols": int(max(range(4), key=lambda i: trace[-1][i])),
                    "posterior_symbols": [round(v, 9) for v in trace[-1]], "trace_symbols": r(trace), "predictive_symbols": r(pred),
                    "predictive_habit": r(G.habit_predictive(sym))})
    print(json.dumps({"records": out}, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
