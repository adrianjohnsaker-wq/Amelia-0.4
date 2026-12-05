"""Development control, declared before it was run. Prediction: at geo = 0 the substrate has no place structure, so R and S are the same
process in law and the mean R-minus-S lifetime is near zero; with geography the R-minus-S difference is positive and grows with geo.
Fresh development seeds (700701-700800), the frozen setting otherwise, arms R, S and P, no forks. Not part of the probe's analyses.

Run from the folder flow1:   python3 dev/extras/geo_control.py"""
import json
import os
import sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_probe as fp, flow1_measures as fx, flow1_model as fm

rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
settings = {"geo=%.1f" % g: dict(rec["params"], geo=g) for g in (0.0, 0.3, 0.6, 0.8)}
seeds = fp.seed_list(100, 700701)
meta, rows = fp.sweep(settings, seeds, 500, os.path.join(ROOT, "dev", "geo_control.json"), workers=3, fork=None, arms=("R", "S", "P"))
print("done in %.0fs" % meta["seconds"])
T = rec["params"]["T"]
for name in settings:
    by = {a: {r["seed"]: r for r in rows if r["setting"] == name and r["arm"] == a} for a in ("R", "S", "P")}
    life = {a: np.array([fp.lifetime_of(by[a][s], T) for s in seeds], float) for a in by}
    rs = fx.signflip_test(life["R"] - life["S"], "two-sided")
    rp = fx.signflip_test(life["R"] - life["P"], "two-sided")
    print("%-8s alive at T  R %3d  S %3d  P %3d | R-S mean %+7.1f (SE %5.1f) R longer %2d shorter %2d p=%.4f | R-P mean %+7.1f (SE %5.1f) p=%.3f" % (
        name, sum(r["alive"] for r in by["R"].values()), sum(r["alive"] for r in by["S"].values()), sum(r["alive"] for r in by["P"].values()),
        rs["mean"], rs["se"], rs["positive"], rs["negative"], rs["p"], rp["mean"], rp["se"], rp["p"]))
