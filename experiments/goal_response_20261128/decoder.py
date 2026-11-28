#!/usr/bin/env python3
"""The blind reader of the live-lineage task. A separate process; it reads one whitelisted structured input and nothing else.

It sees, for each trial, only the interface's own events (origin, destination, the probability row with the partner's cue, the probability row without it,
the cue the interface sent). It never receives a partner zone, a stance, a seed, a salt, a hash or a source symbol. Its model of the partner is a fresh 0.4
Numogram (the reader's own structure). Python 3.8 compatible."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402

INPUT_KEYS = {"calibration", "trials"}
CALIBRATION_KEYS = {"delta", "hazard", "reseat", "kappa_b", "kappa_a", "steps"}


def validate_event(e):
    if set(e) != set(G.EVENT_KEYS):
        raise ValueError("decoder received non-whitelisted event keys")
    origin, dest, challenge = int(e["origin"]), int(e["destination"]), int(e["challenge"])
    if not (0 <= origin < G.ZONES and 0 <= dest < G.ZONES and challenge == origin):
        raise ValueError("out-of-range event")
    for key in ("probabilities", "neutral_probabilities"):
        a = e[key]
        if len(a) != G.ZONES or any((not math.isfinite(float(x))) or float(x) < 0 for x in a):
            raise ValueError("invalid probability vector")
        if abs(sum(float(x) for x in a) - 1.0) > 1e-4:
            raise ValueError("probability vector does not sum to one")


def read_trial(ref, calibration, trial):
    if set(trial) != set(G.TRIAL_KEYS) or len(trial["events"]) != calibration["steps"]:
        raise ValueError("non-whitelisted trial keys or wrong number of events")
    for e in trial["events"]:
        validate_event(e)
    delta, hazard, reseat = float(calibration["delta"]), float(calibration["hazard"]), bool(calibration["reseat"])
    pf, tf = G.read_episode(trial["events"], ref, delta, hazard, reseat, "field")
    pp, tp = G.read_episode(trial["events"], ref, delta, hazard, reseat, "path")
    pb, _ = G.read_episode(trial["events"], ref, delta, 0.0, reseat, "field", None, 3)      # the structure-only reader: the interface's own gates and no stance
    r = lambda rows: [[round(v, 9) for v in row] for row in rows]
    return {"case_id": trial["case_id"], "condition": trial["condition"], "stance_field": int(max(range(4), key=lambda i: tf[-1][i])),
            "stance_path": int(max(range(4), key=lambda i: tp[-1][i])), "posterior_field": r([tf[-1]])[0], "posterior_path": r([tp[-1]])[0],
            "trace_field": r(tf), "predictive_field": r(pf), "predictive_path": r(pp), "predictive_field_blind": r(pb)}


def main():
    incoming = json.load(sys.stdin)
    if set(incoming) != INPUT_KEYS or set(incoming["calibration"]) != CALIBRATION_KEYS:
        raise ValueError("decoder received non-whitelisted top-level keys")
    cal = incoming["calibration"]
    ref = G.Reference(float(cal["kappa_b"]), float(cal["kappa_a"]))
    print(json.dumps({"records": [read_trial(ref, cal, t) for t in incoming["trials"]]}, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
