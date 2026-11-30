#!/usr/bin/env python3
"""The blind readers of GOAL-RESPONSE-4: a separate process that reads only the interface's own events and the fitted, unlabelled tables. It never receives
an answer, a label, a seed, a salt or a hash. Its output is the causal predictive of the population's next answer under the four-class mixture (the
hidden-label reader) and under one class (the unlabelled single reader). Python 3.8 compatible."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib4 as L4  # noqa: E402
G = L4.G
GR2 = os.path.abspath(os.path.join(HERE, '..', 'goal_response_20261128'))
if GR2 not in sys.path:
    sys.path.insert(0, GR2)
import decoder as D2  # noqa: E402  (the sealed GOAL-RESPONSE-2 event whitelist)

INPUT_KEYS = {"calibration", "trials"}
CALIBRATION_KEYS = {"K4", "K1"}
TRIAL_KEYS = {"case_id", "condition", "events"}


def r6(a):
    return [[round(float(v), 6) for v in row] for row in a]


def main():
    incoming = json.load(sys.stdin)
    if set(incoming) != INPUT_KEYS or set(incoming["calibration"]) != CALIBRATION_KEYS:
        raise ValueError("decoder received non-whitelisted top-level keys")
    cal = incoming["calibration"]
    P4 = np.array(cal["K4"]["P3"])
    pi4 = np.array(cal["K4"]["pi"])
    P1 = np.array(cal["K1"]["P3"])
    pi1 = np.array(cal["K1"]["pi"])
    out = []
    for t in incoming["trials"]:
        if set(t) != TRIAL_KEYS or len(t["events"]) != G.STEPS:
            raise ValueError("non-whitelisted trial keys or wrong number of events")
        for e in t["events"]:
            D2.validate_event(e)
        ell = np.array([G.field_likelihood(e) for e in t["events"]])[None]
        ys = np.array([[int(e["origin"]) for e in t["events"]]])
        p4 = L4.predictive(P4, pi4, ell, ys)[0]
        p1 = L4.predictive(P1, pi1, ell, ys)[0]
        out.append({"case_id": t["case_id"], "condition": t["condition"], "predictive_mix": r6(p4), "predictive_single": r6(p1)})
    print(json.dumps({"records": out}, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
