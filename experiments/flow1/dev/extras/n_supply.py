"""Descriptive extra, development seeds only, outside the pre-declared analysis. Declared before it was run.

Question: on the substrate the selection rule froze (geo 0.6, cascade 0.10), is there any supply in the SR-1 grid at which the heat arm N
keeps a loop alive to the horizon? The primary run found N extinct in all 200 runs at the chosen supply (n_in 3, ambient 12). If N lives
nowhere in the grid, a setting at which P1 can be read needs a richer supply than the grid reaches.

Arm N alone, T = 6,000, 30 development seeds (700801-700830, disjoint from the selection, check and geography-control seeds), the 12
supply settings of the SR-1 grid, no forks. Nothing is chosen from it.

Run from the folder flow1:   python3 dev/extras/n_supply.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_probe as fp                                    # noqa: E402

rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
settings = {"n_in=%d ambient=%d" % (n, a): dict(rec["params"], n_in=n, ambient=a) for n in (2, 3, 4) for a in (4, 8, 12, 16)}
seeds = fp.seed_list(30, 700801)
meta, rows = fp.sweep(settings, seeds, 500, os.path.join(ROOT, "dev", "n_supply.json"), workers=4, fork=None, arms=("N",))
print("done in %.0fs" % meta["seconds"])
T = rec["params"]["T"]
print("heat arm N: runs with a loop alive at T, and mean lifetime (censored at T), 30 seeds per supply")
print("%-18s %s" % ("", "  ".join("amb %-2d" % a for a in (4, 8, 12, 16))))
for n in (2, 3, 4):
    cells = []
    for a in (4, 8, 12, 16):
        rs = [r for r in rows if r["setting"] == "n_in=%d ambient=%d" % (n, a)]
        cells.append("%2d  %6.0f" % (sum(1 for r in rs if r["alive"]), np.mean([fp.lifetime_of(r, T) for r in rs])))
    print("n_in=%d             %s" % (n, "  ".join(cells)))
