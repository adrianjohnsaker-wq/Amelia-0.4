"""FLOW-1 stage 0, test H1: a post hoc look at what carries the loss.   DEVELOPMENT ONLY.   POST HOC.

Written and run AFTER the result of test H1 (dev/extras/recurrence_test.py, dev/recurrence_test.json) had been read. It is not part of the declared
test, it adds no seed, and its numbers are descriptive. It asks one question the declared analysis could not: within a kind of birth, does the
viability index of a world go with the mean traits its loops hold at the fork tick, or with how many loops there are then?

    python3 dev/extras/recurrence_posthoc.py > dev/extras/recurrence_posthoc_output.txt

Ordinary least squares (numpy only), over the worlds with a loop alive at the fork tick, of the viability index at the calibrated strengths
(vi_cal) on the mean early and the mean linking of the loops alive at the fork tick (per 0.1 of the trait) and on the number of loops then (per 5).
Kind copy has no variation in traits (all 0), so only its size is used. The "early * linking" line adds their product, because part A found that a
high early is good only when linking is low.
"""
from __future__ import annotations

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "recurrence_test.json")


def ols(columns, y, names):
    X = np.column_stack([np.ones(len(y))] + list(columns))
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    n, k = X.shape
    s2 = resid @ resid / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1.0 - (resid @ resid) / ((y - y.mean()) ** 2).sum()
    cells = "  ".join("%s %+.4f (SE %.4f)" % (nm, b, s) for nm, b, s in zip(["const"] + list(names), beta, se))
    return "n=%d  R2=%.3f  %s" % (n, r2, cells)


def main():
    rows = [r for r in json.load(open(DATA))["rows"] if r["alive_at_fork"]]
    print("POST HOC (run after the result of H1 was read; descriptive; not part of the declared test). Data: dev/recurrence_test.json,")
    print("worlds with a loop alive at the fork tick, viability index at the calibrated strengths on the mean traits there and the loop count.")
    for kind in ("one", "several"):
        rr = [r for r in rows if r["kind"] == kind]
        y = np.array([r["vi_cal"] for r in rr])
        early = np.array([r["log_fork"][0][0] for r in rr])
        link = np.array([r["log_fork"][1][0] for r in rr])
        size = np.array([r["n_at_fork"] for r in rr], dtype=float)
        print("\nkind %s: mean early %.3f (sd across worlds %.3f), mean linking %.3f (sd %.3f), correlation of the two %.2f"
              % (kind, early.mean(), early.std(), link.mean(), link.std(), np.corrcoef(early, link)[0, 1]))
        print("  traits and size     ", ols([early * 10, link * 10, size / 5.0], y, ["early/0.1", "linking/0.1", "size/5"]))
        print("  traits only         ", ols([early * 10, link * 10], y, ["early/0.1", "linking/0.1"]))
        print("  with early * linking", ols([early, link, early * link, size / 5.0], y, ["early", "linking", "early*linking", "size/5"]))
    rr = [r for r in rows if r["kind"] == "copy"]
    y = np.array([r["vi_cal"] for r in rr])
    size = np.array([r["n_at_fork"] for r in rr], dtype=float)
    print("\nkind copy (traits all 0):")
    print("  size only           ", ols([size / 5.0], y, ["size/5"]))


if __name__ == "__main__":
    main()
