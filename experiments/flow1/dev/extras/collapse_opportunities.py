"""Probe C1 of the amendments of 7 December 2026: collapse and creative opportunities. DEVELOPMENT SEEDS ONLY, descriptive, nothing
registered or sealed. The rule and the prediction were written into the design note ("Amendments of 7 December 2026") before it was run.
Not covered by the tests (it only reads the fork machinery the tests cover).

The operator's claim, first half: collapse (deterritorialization) gives more creative opportunities. Read here as: after a collapse, loops
form more links and more births per loop-tick than after none. The setting is SR-1 itself (the A1 setting of the entropy retest),
arms R and S, the 100 development seeds 700831-700930 of the entropy retest. Each run is stepped to tick 5,000; if a loop is alive then,
it is forked at the default strengths (cull 0.5, starve 0.5, thin 0.5, shift 1), four replicates of each kind and four of the undisturbed
fork, and every fork is run to the horizon (6,000). Over a fork's remaining 1,000 ticks, `links per loop-tick` is the links formed divided
by the sum of the loops alive over those ticks, and `births per loop-tick` likewise; a fork with no loop-tick in the window has no rate.
The rate of a seed and kind is the mean over the forks that have one. Cull and shift are the territorial collapses (loops lost, the supply
displaced) and carry the prediction: both rates above the undisturbed fork's, paired by seed, one-sided 0.05 with no correction. Starve and
thin cut resources and are comparators.

What it cannot show: the claim's second half, the positive feedback (new connections making the next collapse more fertile), because a
loop cannot change the substrate in this engine.

Run from the folder flow1:   python3 dev/extras/collapse_opportunities.py [--report-only]"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_measures as fx                                  # noqa: E402
import flow1_model as fm                                     # noqa: E402

OUT = os.path.join(ROOT, "dev", "collapse_opportunities.json")
SEEDS = list(range(700831, 700931))
ARMS = ("R", "S")
FORK_AT = 5000
M = 4


def evaluate(task):
    arm, seed = task
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    sub = fm.make_substrate(p, seed)
    w = fm.World(sub, arm)
    while w.t < FORK_AT:
        w.step()
    rows = []
    if not w.occ.any():
        return {"arm": arm, "seed": seed, "alive_at_fork": False, "rows": rows}
    n0 = int(w.occ.sum())
    for kind in fm.PERTURBATIONS:
        for j in range(M):
            f = w.fork(kind, j)
            while f.t < p.T:
                f.step()
            s = f.series
            lt = int(s["n_alive"][FORK_AT:].sum())
            rows.append(dict(kind=kind, rep=j, alive=bool(f.occ.any()), loop_ticks=lt, links=int(s["formed"][FORK_AT:].sum()),
                             births=int(s["births"][FORK_AT:].sum()), n_after=int(f.series["n_alive"][FORK_AT]), n_before=n0))
    return {"arm": arm, "seed": seed, "alive_at_fork": True, "rows": rows}


def run_all(workers=4):
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(evaluate, [(a, s) for a in ARMS for s in SEEDS], chunksize=1))
    meta = {"dev_only": True, "setting": "SR-1 (A1)", "seeds": [SEEDS[0], SEEDS[-1], len(SEEDS)], "fork_at": FORK_AT, "m": M,
            "doses": fm.DEFAULT_DOSE, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    json.dump({"meta": meta, "parts": parts}, open(OUT, "w"))
    return meta


def report(path=OUT):
    data = json.load(open(path))
    parts = data["parts"]
    print("DEVELOPMENT ONLY. Probe C1: links and births per loop-tick in the 1,000 ticks after a collapse at tick %d (setting %s, seeds %d-%d, "
          "default strengths, %d replicates; %.0f s)" % (data["meta"]["fork_at"], data["meta"]["setting"], data["meta"]["seeds"][0],
                                                         data["meta"]["seeds"][1], data["meta"]["m"], data["meta"]["seconds"]))
    kinds = list(fm.PERTURBATIONS)
    for arm in ARMS:
        mine = [x for x in parts if x["arm"] == arm]
        have = [x for x in mine if x["alive_at_fork"]]
        print("\narm %s: %d of %d runs have a loop alive at the fork tick (median %g loops there)" % (
            arm, len(have), len(mine), np.median([x["rows"][0]["n_before"] for x in have])))
        rate = {k: {} for k in kinds}                       # per kind: seed -> (links rate, births rate, loop-ticks, links, births, alive share)
        for x in have:
            for k in kinds:
                f = [r for r in x["rows"] if r["kind"] == k]
                ok = [r for r in f if r["loop_ticks"] > 0]
                if ok:
                    rate[k][x["seed"]] = (np.mean([r["links"] / r["loop_ticks"] for r in ok]), np.mean([r["births"] / r["loop_ticks"] for r in ok]),
                                          np.mean([r["loop_ticks"] for r in f]), np.mean([r["links"] for r in f]), np.mean([r["births"] for r in f]),
                                          np.mean([r["alive"] for r in f]))
        print("    %-7s %6s %14s %16s %12s %9s %9s %10s" % ("kind", "seeds", "links/loop-tick", "births/loop-tick", "loop-ticks", "links", "births", "alive at T"))
        for k in kinds:
            v = list(rate[k].values())
            if v:
                print("    %-7s %6d %14.5f %16.5f %12.1f %9.2f %9.2f %10.3f" % (k, len(v), *[float(np.mean([x[i] for x in v])) for i in range(6)]))
        print("    collapse minus the undisturbed fork, paired by seed (seeds with a rate in both):")
        for k in kinds[1:]:
            common = sorted(set(rate[k]) & set(rate["none"]))
            for i, name in ((0, "links"), (1, "births")):
                d = np.array([rate[k][s][i] - rate["none"][s][i] for s in common])
                one, two = fx.signflip_test(d, "greater"), fx.signflip_test(d, "two-sided")
                verdict = ""
                if k in ("cull", "shift"):
                    verdict = "supported" if one["mean"] > 0 and one["p"] < 0.05 else ("CONTRADICTED" if one["mean"] < 0 and two["p"] < 0.05 else "not distinguished")
                else:
                    verdict = "(comparator)"
                print("      %-7s %-7s n=%-3d %+10.5f (SE %.5f)  one-sided p=%-9.3g two-sided p=%-9.3g %s" % (
                    k, name, len(common), one["mean"], one["se"], one["p"], two["p"], verdict))


if __name__ == "__main__":
    if "--report-only" not in sys.argv:
        print("running %d arms x %d seeds, forks at tick %d ..." % (len(ARMS), len(SEEDS), FORK_AT), flush=True)
        print("done in %.0f s" % run_all()["seconds"])
    report()
