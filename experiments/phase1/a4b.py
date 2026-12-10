#!/usr/bin/env python3
"""Phase 1 Amendment 1: A4b instrument sensitivity at 192 pairs."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
os.chdir(ROOT)
for _p in (ROOT, os.path.join(ROOT, "experiments", "p316")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

spec = importlib.util.spec_from_file_location("phase1_run", os.path.join(HERE, "run.py"))
P1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P1)

N_PAIRS = 192
DRAWS = 999
SQRT2 = 2 ** 0.5
SEED_BASE = 3940000
NULL_DRAW_BASE = 4040000
POWER_MAIN_DRAW_BASE = 4440000
POWER_MARGIN_DRAW_BASE = 4540000
NULL_REPS = 300
POWER_REPS = 100
DZ_MAIN = 0.25
DZ_MARGIN = 0.20
FPR_MAX = 0.03
POWER_MIN = 0.80


def run(smoke):
    hashes = {}
    for rel, expected in P1.FROZEN.items():
        actual = P1.sha256_file(os.path.join(ROOT, rel))
        hashes[rel] = {"expected": expected, "actual": actual, "ok": actual == expected}
    hashes_ok = all(v["ok"] for v in hashes.values())

    mod = P1.load_module("frozen_a4b", P1.A1_RUNNER)
    mod.DRAWS = 200 if smoke else DRAWS
    keys = mod.GEOM_KEYS
    n_pairs = 24 if smoke else N_PAIRS
    seed0 = 3999000 if smoke else SEED_BASE
    nd = 3999300 if smoke else NULL_DRAW_BASE
    pm = 3999500 if smoke else POWER_MAIN_DRAW_BASE
    pg = 3999700 if smoke else POWER_MARGIN_DRAW_BASE
    nrep = 6 if smoke else NULL_REPS
    prep = 6 if smoke else POWER_REPS

    null_p = null_conj = 0
    for i in range(nrep):
        rng = random.Random(seed0 + i)
        l, r = P1.synthetic_pairs(rng, n_pairs, keys, 0.0)
        res = mod.multivar(l, r, nd + i)
        null_p += res["p"] <= 0.01
        null_conj += P1.conjunction(res)

    def power(dz, base_seed, draw_base):
        hit = 0
        for i in range(prep):
            rng = random.Random(base_seed + i)
            l, r = P1.synthetic_pairs(rng, n_pairs, keys, dz * SQRT2)
            hit += P1.conjunction(mod.multivar(l, r, draw_base + i))
        return hit / prep

    pw_main = power(DZ_MAIN, seed0 + 100000, pm)
    pw_margin = power(DZ_MARGIN, seed0 + 200000, pg)
    fpr_p, fpr_c = null_p / nrep, null_conj / nrep
    checks = {
        "frozen_hashes": hashes_ok,
        "null_fpr": fpr_p <= FPR_MAX and fpr_c <= FPR_MAX,
        "power_dz_0.25": pw_main >= POWER_MIN,
    }
    verdict = "SMOKE" if smoke else ("PASS" if all(checks.values()) else "FAIL")
    return {
        "test": "A4b", "smoke": smoke, "verdict": verdict, "checks": checks,
        "n_pairs": n_pairs, "draws": mod.DRAWS, "null_reps": nrep, "power_reps": prep,
        "fpr_p_le_0.01": fpr_p, "fpr_conjunction": fpr_c,
        "power_conjunction_dz_0.25": pw_main, "power_conjunction_dz_0.20_reported": pw_margin,
        "frozen_hashes": hashes, "wrapper_sha256": P1.sha256_file(os.path.join(HERE, "run.py")),
        "a4b_sha256": P1.sha256_file(os.path.abspath(__file__)),
        "amendment_sha256": P1.sha256_file(os.path.join(HERE, "AMENDMENT_1.md")),
        "python": sys.version.split()[0],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="experiments/phase1/results_a4b")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    res = run(a.smoke)
    with open(os.path.join(out, "A4b.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, sort_keys=True)
    lines = ["# Phase 1 Amendment 1: A4b result", "",
             "- verdict: **{}**".format(res["verdict"]),
             "- frozen hashes match: {}".format(res["checks"]["frozen_hashes"]),
             "- null false-positive rate at 192 pairs: p <= 0.01 {:.4f}; conjunction {:.4f} ({} reps)".format(
                 res["fpr_p_le_0.01"], res["fpr_conjunction"], res["null_reps"]),
             "- planted detection at d_z 0.25: {:.3f} ({} reps; required 0.80)".format(res["power_conjunction_dz_0.25"], res["power_reps"]),
             "- planted detection at d_z 0.20 (reported only): {:.3f}".format(res["power_conjunction_dz_0.20_reported"]),
             "- Python {}".format(res["python"]), "",
             "Original A4 FAIL is unchanged. This result is not re-scored against any other threshold."]
    with open(os.path.join(out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps({k: res[k] for k in ("verdict", "checks", "fpr_p_le_0.01", "fpr_conjunction",
                                          "power_conjunction_dz_0.25", "power_conjunction_dz_0.20_reported")}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
