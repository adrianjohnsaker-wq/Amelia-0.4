"""Descriptive, development seeds only: where do the loops alive at T sit, by arm? Not a registered measure; not part of the probe.

Run from the folder flow1:   python3 dev/extras/where_loops_sit.py"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_model as fm

rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
P = rec["params"]
SEEDS = list(range(700501, 700541))          # 40 of the check seeds (development seeds)
assert all(700001 <= s <= 700999 for s in SEEDS)

def one(task):
    seed, arm = task
    p = fm.Params(**P)
    sub = fm.make_substrate(p, seed)
    w = fm.World(sub, arm)
    for _ in range(p.T):
        w.step()
    occ = w.occ.copy()
    return seed, arm, occ.sum(axis=1).tolist()          # loops per row (rows are axis 0)

if __name__ == "__main__":
    tasks = [(s, a) for s in SEEDS for a in ("R", "S", "P")]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(one, tasks, chunksize=1))
    L = P["L"]
    cos = np.cos(2 * np.pi * np.arange(L) / L)
    hot, cold = cos > 0.01, cos < -0.01
    for arm in ("R", "S", "P"):
        rows = np.array([r[2] for r in res if r[1] == arm], float)
        alive = rows.sum(axis=1) > 0
        rows = rows[alive]
        share_hot = rows[:, hot].sum(axis=1) / rows.sum(axis=1)
        ratio = rows[:, hot].sum(axis=1) / np.maximum(rows[:, cold].sum(axis=1), 1)
        print("%s  runs alive at T %2d of %d   mean loops %5.1f   share of loops in the 3 hot rows: mean %.3f median %.3f (uniform would be 0.375)   hot:cold loops median %.2f" % (
            arm, alive.sum(), len(SEEDS), rows.sum(axis=1).mean(), share_hot.mean(), np.median(share_hot), np.median(ratio)))
