#!/usr/bin/env python3
"""The reference readers of GOAL-RESPONSE-3: the ones that see the partner's zones (the symbols), with the same learned table; the habit baseline. A separate process, sealed with
the blind decoder before the reveal. It never sees a policy, a seed or a hash. Python 3.8 compatible."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib3 as G3  # noqa: E402
G = G3.G


def main():
    incoming = json.load(sys.stdin)
    cal = incoming["calibration"]
    ref = G3.LearnedRef(G3.Model.from_json(cal["model"]), float(cal["kappa_a"]))
    r = lambda rows: [[round(v, 6) for v in row] for row in rows]
    out = []
    for t in incoming["trials"]:
        sym = [int(x) for x in t["symbols"]]
        pred, trace = G3.read_episode3(t["events"], ref, float(cal["hazard"]), "symbols", sym)
        pb, _ = G3.read_episode3(t["events"], ref, 0.0, "symbols", sym, G3.IND)
        pm, _ = G3.read_episode3(t["events"], ref, G3.MIX_HAZARD, "symbols", sym)
        out.append({"case_id": t["case_id"], "condition": t["condition"], "stance_symbols": int(max(range(4), key=lambda i: trace[-1][i])),
                    "posterior_symbols": [round(v, 6) for v in trace[-1]], "predictive_symbols": r(pred), "predictive_symbols_blind": r(pb), "predictive_symbols_mixed": r(pm),
                    "predictive_habit": r(G.habit_predictive(sym))})
    print(json.dumps({"records": out}, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
