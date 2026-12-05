"""Descriptive extra, development seeds only, outside the pre-declared analysis. Declared before it was run.

Why: geo_control.py predicted R minus S near zero at geo = 0. That premise was wrong while the cascade is on, because the cascade makes R's
release sites cluster in space and time and S's sites are drawn uniformly and independently. This control removes the cascade, to ask two
things. (a) With neither geography nor cascade, are R and S close? Not exactly: R's sites repeat at cells that hold form, S's do not, so the
prediction is only that the mean difference lies within about two standard errors of zero. (b) With geography but no cascade (geo 0.6), is
R minus S still positive, and is it about the size it has with the cascade (+398 at cascade 0.10 in geo_control.py, +389 in the primary
run)? The size at cascade 0 is not predicted: whether the cascade does anything for P2 is the open question.

Arms R and S, T = 6,000, the frozen setting otherwise, 100 development seeds (700701-700800, as in geo_control.py), no forks.

Run from the folder flow1:   python3 dev/extras/cascade_control.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_probe as fp                                    # noqa: E402
import flow1_measures as fx                                 # noqa: E402

rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
settings = {"geo=%.1f cascade=0" % g: dict(rec["params"], geo=g, cascade=0.0) for g in (0.0, 0.6)}
seeds = fp.seed_list(100, 700701)
meta, rows = fp.sweep(settings, seeds, 500, os.path.join(ROOT, "dev", "cascade_control.json"), workers=4, fork=None, arms=("R", "S"))
print("done in %.0fs" % meta["seconds"])
T = rec["params"]["T"]
for name in settings:
    by = {a: {r["seed"]: r for r in rows if r["setting"] == name and r["arm"] == a} for a in ("R", "S")}
    life = {a: np.array([fp.lifetime_of(by[a][s], T) for s in seeds], float) for a in by}
    rs = fx.signflip_test(life["R"] - life["S"], "two-sided")
    print("%-20s alive at T  R %3d  S %3d | R-S mean %+7.1f (SE %5.1f) R longer %2d shorter %2d p=%.4f" % (
        name, sum(r["alive"] for r in by["R"].values()), sum(r["alive"] for r in by["S"].values()), rs["mean"], rs["se"], rs["positive"], rs["negative"], rs["p"]))
