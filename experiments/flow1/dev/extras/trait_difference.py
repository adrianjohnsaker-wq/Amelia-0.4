"""Exploration, part B, for proposal 2 of 7 December 2026 (recurrence with difference): what sets the three kinds of birth apart when the
difference is made large, and from which start? DEVELOPMENT SEEDS 700201-700240 ONLY (the seeds of part A, `trait_balance.py`);
nothing is registered or sealed. This is an exploration: it decides nothing by itself, and the test H1 is declared in the design note
before it is run on other seeds (700301-).

Part A (output in dev/extras/trait_balance_output.txt) found that (a) the two traits matter (the viability index runs from 0.55 to
0.75 across the nine monomorphic pairs), (b) one pair, early 1 and linking 0, is within one standard error of the best on all five
outcomes, so the shocks do not ask for different traits, and (c) with first loops drawn at random and mu 0.2, step 0.1 the populations
are nearly clones at the fork tick (variance of the traits 0.000 in copy, 0.003 in one, 0.017 in several) and only about half the runs
have a loop alive then, so the paired contrasts between kinds had n of 11 to 14. Part B asks, with the same seeds and the same shocks:

  founders   neutral (all traits 0: the kind copy is then the model of record, bit for bit), mid (0.5, 0.5), or random (uniform);
  strength   weak (mu 0.2, step 0.1: part A) or strong (mu 0.5, step 0.25: each child's traits differ from its parents' by a quarter
             of the range, half the time);
  kind       copy, one, several.

The SR-1 setting of dev/frozen_params.json, arm R, traits on (early span 14, linking span 6), T = 6,000, forks at tick 5,000 (m = 4)
at the strengths of the primary run, as in part A. Run from the folder flow1:
    python3 dev/extras/trait_difference.py [--report-only] [--smoke]
(--smoke runs two seeds at T = 400 into a scratch file, only to see that the code paths run; its numbers mean nothing.)"""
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

SMOKE = "--smoke" in sys.argv
OUT = os.path.join(ROOT, "dev", "trait_difference_smoke.json" if SMOKE else "trait_difference.json")
A_OUT = os.path.join(ROOT, "dev", "trait_balance.json")
SEEDS = list(range(700201, 700203 if SMOKE else 700241))
T_RUN = 400 if SMOKE else 6000
FORK_AT = 300 if SMOKE else 5000
BURN = 100 if SMOKE else fx.BURN_IN
M = 4
DOSES = {"cull": 0.95, "starve": 0.98, "thin": 0.20, "shift": 1.0}
PERT = ("none", "cull", "starve", "thin", "shift")
STRENGTH = {"weak": (0.2, 0.1), "strong": (0.5, 0.25)}

CONFIGS = {}                                                  # name -> dict(founders, kind, strength)
for founders, kinds in (("neutral", (("copy", "weak"), ("one", "weak"), ("several", "weak"), ("one", "strong"), ("several", "strong"))),
                        ("mid", (("copy", "weak"), ("one", "strong"), ("several", "strong"))),
                        ("random", (("copy", "weak"), ("one", "strong"), ("several", "strong")))):
    for kind, strength in kinds:
        CONFIGS["%s %s %s" % (founders, kind, strength if kind != "copy" else "-")] = dict(founders=founders, kind=kind, strength=strength)


def base_params():
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.cascade, p.n_in, p.ambient, p.b, p.birth, p.link_on) == (0.6, 0.10, 3, 12, 0.25, True, True)
    return p.with_(T=T_RUN, traits=True, early_span=14, link_span=6.0)


def founders_for(spec, n0):
    if spec == "random":
        return None
    return np.full((2, n0), 0.0 if spec == "neutral" else 0.5)


def evaluate(task):
    name, seed = task
    cfg = CONFIGS[name]
    mu, step = STRENGTH[cfg["strength"]]
    p = base_params().with_(birth_kind=cfg["kind"], mu=mu, mut_step=step)
    sub = fm.make_substrate(p, seed)
    run = fm.run_arm(sub, "R", fork_at=FORK_AT, m=M, doses=DOSES, founders=founders_for(cfg["founders"], p.n0))
    s, tr = run.series, run.traits
    row = dict(config=name, seed=seed, alive=bool(s["n_alive"][-1] > 0), lifetime=fx.lifetime(s["n_alive"]),
               births=int(s["births"].sum()), links=int(s["formed"].sum()), mean_loops=float(s["n_alive"][BURN:].mean()),
               n_at_fork=int(s["n_alive"][FORK_AT - 1]), co_hist=[int(x) for x in tr["co_hist"]],
               log_fork=[[float(v) for v in tr["log"][FORK_AT - 1, k]] for k in range(2)],
               log_end=[[float(v) for v in tr["log"][-1, k]] for k in range(2)])
    if run.forks is not None:
        v = fx.viability_index(run.forks)
        row.update(vi=v["vi"], base=v["base"], breadth=v["breadth"], profile=v["profile"])
    return row


def run_all(workers=4, out=OUT):
    tasks = [(c, s) for c in CONFIGS for s in SEEDS]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(evaluate, tasks, chunksize=1))
    meta = {"dev_only": True, "smoke": SMOKE, "configs": list(CONFIGS), "seeds": [SEEDS[0], SEEDS[-1], len(SEEDS)], "T": T_RUN, "fork_at": FORK_AT,
            "m": M, "doses": DOSES, "strength": STRENGTH, "params": base_params().__dict__, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    json.dump({"meta": meta, "rows": rows}, open(out, "w"))
    return meta


# ---------------------------------------------------------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------------------------------------------------------

def col(rows, key, sub=None, where=None):
    out = {}
    for r in rows:
        if where is not None and not where(r):
            continue
        v = r.get(key)
        if v is None:
            continue
        if sub is not None:
            v = v[sub]
        out[r["seed"]] = v
    return out


def mean_se(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return float("nan"), float("nan"), 0
    return float(x.mean()), (float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")), len(x)


def paired(a, b):
    common = sorted(set(a) & set(b))
    return np.array([a[s] - b[s] for s in common], float)


def contrast(label, d):
    d = d[np.isfinite(d)]
    if len(d) < 2:
        print("     %-44s n=%d" % (label, len(d)))
        return
    t = fx.signflip_test(d, "two-sided")
    print("     %-44s n=%-3d %+8.3f (SE %.3f)  p=%.3g" % (label, t["n"], t["mean"], t["se"], t["p"]))


def report(path=OUT):
    data = json.load(open(path))
    meta, rows = data["meta"], data["rows"]
    by = {c: [r for r in rows if r["config"] == c] for c in meta["configs"]}
    print("DEVELOPMENT ONLY. Exploration, part B, for the traits (R4): the SR-1 setting, arm R, seeds %d-%d (%d), T = %d, forks at %d (m = %d) at %s" % (
        meta["seeds"][0], meta["seeds"][1], meta["seeds"][2], meta["T"], meta["fork_at"], meta["m"], meta["doses"]))
    print("  strengths %s (mu, step); %.0f seconds, numpy %s. Nothing here is a registered result; mean and standard error over seeds.\n" % (
        meta["strength"], meta["seconds"], meta["numpy"]))

    print("1. The runs. n@fork is over the runs with a loop alive at the fork tick; the trait columns are the mean over those runs of the mean and of the")
    print("   variance among the loops alive at the fork tick; the shares are the share of forks that keep a loop alive to T.")
    print("   %-24s %5s %8s %6s %6s %6s | %-11s %-11s | %-6s %-6s %-6s %-6s %-6s | %s" % (
        "config", "alive", "lifetime", "births", "links", "n@fork", "mean e, k", "variance", "none", "cull", "starve", "thin", "shift", "vi (SE), n"))
    for c in meta["configs"]:
        rs = by[c]
        nf = [r["n_at_fork"] for r in rs if r["n_at_fork"] > 0]
        fk = [r for r in rs if r["n_at_fork"] > 0]

        def at(i, j):
            v = [r["log_fork"][i][j] for r in fk if np.isfinite(r["log_fork"][i][j])]
            return float(np.mean(v)) if v else float("nan")
        pr = [mean_se(col(rs, "profile", k))[0] for k in PERT]
        vi = mean_se(col(rs, "vi"))
        print("   %-24s %5.2f %8.0f %6.1f %6.1f %6.1f | %.2f, %.2f   | %.3f, %.3f | %s | %.3f (%.3f), %d" % (
            c, np.mean([r["alive"] for r in rs]), np.mean([r["lifetime"] for r in rs]), np.mean([r["births"] for r in rs]),
            np.mean([r["links"] for r in rs]), np.mean(nf) if nf else float("nan"), at(0, 0), at(1, 0), at(0, 1), at(1, 1),
            " ".join("%-6.3f" % x for x in pr), vi[0], vi[1], vi[2]))

    # the check that a monomorphic start with kind copy is a part-A row and the model of record
    if os.path.exists(A_OUT) and not meta["smoke"]:
        a = json.load(open(A_OUT))["rows"]
        for c, ac in (("neutral copy -", "mono e=0.0 k=0.0"), ("mid copy -", "mono e=0.5 k=0.5"), ("random copy -", "random copy")):
            if c not in by:
                continue
            ra = {r["seed"]: r for r in a if r["config"] == ac}
            same = all(ra[r["seed"]][f] == r[f] for r in by[c] for f in ("births", "links", "alive", "lifetime", "n_at_fork") if r["seed"] in ra) and \
                all(ra[r["seed"]].get("vi") == r.get("vi") for r in by[c] if r["seed"] in ra)
            print("   (%s reproduces part A's %r in every seed: %s)" % (c, ac, same))

    print("\n2. Each kind against copy from the same start (same seeds; paired; two-sided sign-flip, descriptive). vi and the shares are over the seeds with a loop")
    print("   alive at the fork tick in both; 'vi, unconditional' counts a run with no loop at the fork tick as 0.")
    for founders in ("neutral", "mid", "random"):
        base = "%s copy -" % founders
        if base not in by:
            continue
        for c in meta["configs"]:
            if not c.startswith(founders) or c == base:
                continue
            print("   %s  minus  %s" % (c, base))
            for key, label in (("vi", "vi"),):
                contrast(label, paired(col(by[c], "vi"), col(by[base], "vi")))
            for k in PERT:
                contrast(k, paired(col(by[c], "profile", k), col(by[base], "profile", k)))
            unc = lambda rs: {r["seed"]: (r["vi"] if "vi" in r else 0.0) for r in rs}      # noqa: E731
            contrast("vi, unconditional", paired(unc(by[c]), unc(by[base])))
            contrast("loops alive at the fork tick", paired(col(by[c], "n_at_fork"), col(by[base], "n_at_fork")))
            contrast("births", paired(col(by[c], "births"), col(by[base], "births")))
            contrast("alive at T", paired(col(by[c], "alive"), col(by[base], "alive")))
            for i, name in enumerate(("early", "linking")):
                contrast("mean %s at the fork tick" % name, paired({r["seed"]: r["log_fork"][i][0] for r in by[c] if r["n_at_fork"] > 0},
                                                                   {r["seed"]: r["log_fork"][i][0] for r in by[base] if r["n_at_fork"] > 0}))
                contrast("variance of %s at the fork tick" % name, paired({r["seed"]: r["log_fork"][i][1] for r in by[c] if r["n_at_fork"] > 0},
                                                                          {r["seed"]: r["log_fork"][i][1] for r in by[base] if r["n_at_fork"] > 0}))

    print("\n3. Several against one, at the same start and strength.")
    for founders in ("neutral", "mid", "random"):
        for strength in ("weak", "strong"):
            a, b = "%s several %s" % (founders, strength), "%s one %s" % (founders, strength)
            if a not in by or b not in by:
                continue
            print("   %s  minus  %s" % (a, b))
            contrast("vi", paired(col(by[a], "vi"), col(by[b], "vi")))
            unc = lambda rs: {r["seed"]: (r["vi"] if "vi" in r else 0.0) for r in rs}          # noqa: E731
            contrast("vi, unconditional", paired(unc(by[a]), unc(by[b])))
            contrast("loops alive at the fork tick", paired(col(by[a], "n_at_fork"), col(by[b], "n_at_fork")))
            contrast("births", paired(col(by[a], "births"), col(by[b], "births")))


if __name__ == "__main__":
    if "--report-only" in sys.argv:
        report()
    else:
        m = run_all()
        print("done in %.0f s" % m["seconds"])
        report()
