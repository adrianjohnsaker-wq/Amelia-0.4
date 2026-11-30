#!/usr/bin/env python3
"""The blind reader of GOAL-RESPONSE-3. A separate process; it reads one whitelisted structured input: the interface's own events (as in GOAL-RESPONSE-2), and the learned table of
the partner (counts from labelled training episodes of the same family at a stated volume). It never receives a partner zone, a policy, a seed, a salt or a hash. Python 3.8 compatible."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib3 as G3  # noqa: E402
import decoder as D2  # noqa: E402  (the sealed GOAL-RESPONSE-2 decoder: its event validation)
G = G3.G

INPUT_KEYS = {"calibration", "trials"}
CALIBRATION_KEYS = {"model", "hazard", "kappa_a", "steps", "volume"}


def read_trial(ref, cal, trial):
    if set(trial) != set(G.TRIAL_KEYS) or len(trial["events"]) != cal["steps"]:
        raise ValueError("non-whitelisted trial keys or wrong number of events")
    for e in trial["events"]:
        D2.validate_event(e)
    h = float(cal["hazard"])
    pf, tf = G3.read_episode3(trial["events"], ref, h, "field")
    pp, tp = G3.read_episode3(trial["events"], ref, h, "path")
    pb, _ = G3.read_episode3(trial["events"], ref, 0.0, "field", None, G3.IND)
    pm, _ = G3.read_episode3(trial["events"], ref, G3.MIX_HAZARD, "field")       # policy-blind: the cue and its average effect, not this partner's policy
    r = lambda rows: [[round(v, 6) for v in row] for row in rows]
    return {"case_id": trial["case_id"], "condition": trial["condition"], "stance_field": int(max(range(4), key=lambda i: tf[-1][i])),
            "stance_path": int(max(range(4), key=lambda i: tp[-1][i])), "posterior_field": [round(v, 6) for v in tf[-1]], "trace_field": r(tf),
            "predictive_field": r(pf), "predictive_path": r(pp), "predictive_field_blind": r(pb), "predictive_field_mixed": r(pm)}


def main():
    incoming = json.load(sys.stdin)
    if set(incoming) != INPUT_KEYS or set(incoming["calibration"]) != CALIBRATION_KEYS:
        raise ValueError("decoder received non-whitelisted top-level keys")
    cal = incoming["calibration"]
    ref = G3.LearnedRef(G3.Model.from_json(cal["model"]), float(cal["kappa_a"]))
    print(json.dumps({"records": [read_trial(ref, cal, t) for t in incoming["trials"]]}, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
