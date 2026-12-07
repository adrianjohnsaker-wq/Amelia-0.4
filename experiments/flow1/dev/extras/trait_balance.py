"""Exploration for proposal 2 of 7 December 2026 (recurrence with difference): do the two heritable traits trade off, and are there enough
births for the kinds of birth to differ? DEVELOPMENT SEEDS 700201-700240 ONLY; nothing is registered or sealed. This is an exploration: it
decides nothing by itself, and the test H1 is declared in the design note before it is run on other seeds (700301-).

The SR-1 setting of dev/frozen_params.json (geography 0.6, cascade 0.10, n_in 3, ambient 12, b 0.25, births and links on, T = 6,000), arm R,
traits on (early_span 14, link_span 6, mu 0.2, mut_step 0.1). Each configuration is run on the 40 seeds; from tick 5,000 every run with a loop
alive is forked four times at each of none, cull, starve, thin and shift at the strengths of the primary run (cull 0.95, starve 0.98,
thin 0.20, shift 1.0), and the share of forks with a loop alive at T gives the viability profile and index (`viability_index`).

  mono      all eight first loops carry the same pair (early, linking), early and linking each 0, 0.5 or 1, kind copy (so the
            population stays monomorphic): is there a pair that is best everywhere, or do the shocks ask for different pairs?
  mix       four first loops carry one extreme pair and four another, kind copy: is a mixture worth more than the mean of its two
            monomorphic populations (diversity at a fixed mean of the traits)?
  random    first loops with traits drawn uniformly, kinds copy, one and several: how many births, how much variance in the traits at
            the fork, and what a first look at the three kinds gives. Not a test: the test is run on seeds not used here.

Run from the folder flow1:   python3 dev/extras/trait_balance.py [--report-only] [--smoke]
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
OUT = os.path.join(ROOT, "dev", "trait_balance_smoke.json" if SMOKE else "trait_balance.json")
SEEDS = list(range(700201, 700203 if SMOKE else 700241))
T_RUN = 400 if SMOKE else 6000
FORK_AT = 300 if SMOKE else 5000
BURN = 100 if SMOKE else fx.BURN_IN
M = 4
DOSES = {"cull": 0.95, "starve": 0.98, "thin": 0.20, "shift": 1.0}
LEVELS = (0.0, 0.5, 1.0)
PERT = ("none", "cull", "starve", "thin", "shift")

CONFIGS = {}
for e in LEVELS:
    for k in LEVELS:
        CONFIGS["mono e=%.1f k=%.1f" % (e, k)] = dict(kind="copy", founders=("const", e, k))
CONFIGS["mix e=0,k=0 + e=1,k=1"] = dict(kind="copy", founders=("mix", (0.0, 0.0), (1.0, 1.0)))
CONFIGS["mix e=1,k=0 + e=0,k=1"] = dict(kind="copy", founders=("mix", (1.0, 0.0), (0.0, 1.0)))
for kind in fm.BIRTH_KINDS:
    CONFIGS["random " + kind] = dict(kind=kind, founders=("random",))


def base_params():
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.cascade, p.n_in, p.ambient, p.b, p.birth, p.link_on) == (0.6, 0.10, 3, 12, 0.25, True, True)
    return p.with_(T=T_RUN, traits=True, mu=0.2, mut_step=0.1, early_span=14, link_span=6.0)


def founders_for(spec, n0):
    if spec[0] == "random":
        return None
    if spec[0] == "const":
        return np.array([[spec[1]] * n0, [spec[2]] * n0], float)
    half = n0 // 2
    a, b = spec[1], spec[2]
    return np.array([[a[0]] * half + [b[0]] * (n0 - half), [a[1]] * half + [b[1]] * (n0 - half)], float)


def evaluate(task):
    name, seed = task
    cfg = CONFIGS[name]
    p = base_params().with_(birth_kind=cfg["kind"])
    sub = fm.make_substrate(p, seed)
    run = fm.run_arm(sub, "R", fork_at=FORK_AT, m=M, doses=DOSES, founders=founders_for(cfg["founders"], p.n0))
    s, tr = run.series, run.traits
    row = dict(config=name, seed=seed, alive=bool(s["n_alive"][-1] > 0), lifetime=fx.lifetime(s["n_alive"]),
               births=int(s["births"].sum()), links=int(s["formed"].sum()), mean_loops=float(s["n_alive"][BURN:].mean()),
               n_at_fork=int(s["n_alive"][FORK_AT - 1]), co_hist=[int(x) for x in tr["co_hist"]],
               log_fork=[[float(v) for v in tr["log"][FORK_AT - 1, k]] for k in range(2)],
               log_end=[[float(v) for v in tr["log"][-1, k]] for k in range(2)],
               log_start=[[float(v) for v in tr["log"][0, k]] for k in range(2)])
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
            "m": M, "doses": DOSES, "params": base_params().__dict__, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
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
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan"), len(x)


def paired(a, b):
    common = sorted(set(a) & set(b))
    return np.array([a[s] - b[s] for s in common], float)


def report(path=OUT):
    data = json.load(open(path))
    meta, rows = data["meta"], data["rows"]
    by = {c: [r for r in rows if r["config"] == c] for c in meta["configs"]}
    print("DEVELOPMENT ONLY. Exploration for the traits (R4): the SR-1 setting, arm R, seeds %d-%d (%d), T = %d, forks at %d (m = %d) at %s"
          % (meta["seeds"][0], meta["seeds"][1], meta["seeds"][2], meta["T"], meta["fork_at"], meta["m"], meta["doses"]))
    print("  (%.0f seconds, numpy %s). Nothing here is a registered result; mean and standard error over seeds.\n" % (meta["seconds"], meta["numpy"]))

    def prof(rs, k):
        return mean_se(col(rs, "profile", k))

    print("1. The first loops all alike (kind copy: the population stays monomorphic). early divides at a lower store; linking raises the rate of links.")
    print("   %-24s %6s %9s %7s %7s %7s | %-6s %-6s %-6s %-6s %-6s | %-12s" % (
        "pair", "alive", "lifetime", "births", "links", "n@fork", "none", "cull", "starve", "thin", "shift", "vi"))
    best = {k: [] for k in PERT}
    mono = [c for c in by if c.startswith("mono")]
    cell_prof = {}
    for c in mono + [c for c in by if c.startswith("mix")]:
        rs = by[c]
        a = np.mean([r["alive"] for r in rs])
        lt = np.mean([r["lifetime"] for r in rs])
        bi, li = np.mean([r["births"] for r in rs]), np.mean([r["links"] for r in rs])
        nf = np.mean([r["n_at_fork"] for r in rs if r["n_at_fork"] > 0] or [float("nan")])
        pr = {k: prof(rs, k) for k in PERT}
        vi = mean_se(col(rs, "vi"))
        cell_prof[c] = dict(pr, vi=vi)
        print("   %-24s %6.2f %9.0f %7.1f %7.1f %7.1f | %s | %.3f (%.3f)" % (
            c, a, lt, bi, li, nf, " ".join("%-6.3f" % pr[k][0] for k in PERT), vi[0], vi[1]))
    print("   (the share of forks that keep a loop alive to T, per perturbation; vi is the mean of the four shocks; the standard errors are about 0.03-0.06.)")
    # is there a pair that is best everywhere?
    print("\n   For each outcome, the pairs within one standard error of the best monomorphic pair:")
    heads = {}
    for k in PERT + ("vi",):
        vals = {c: cell_prof[c][k] for c in mono}
        top = max(vals, key=lambda c: vals[c][0])
        thr = vals[top][0] - max(vals[top][1], 0.0)
        heads[k] = {c for c in mono if vals[c][0] >= thr}
        print("     %-7s best %-16s (%.3f)   joint best: %s" % (k, top.replace("mono ", ""), vals[top][0], ", ".join(sorted(c.replace("mono ", "") for c in heads[k]))))
    allbest = set.intersection(*[heads[k] for k in ("none", "cull", "starve", "thin", "shift")])
    print("   Pairs in the joint-best set of all five outcomes: %s" % (", ".join(sorted(c.replace("mono ", "") for c in allbest)) or "none"))

    print("\n2. A mixture against the mean of its two monomorphic populations (same seeds; mix minus half the sum; two-sided sign-flip p, descriptive).")
    for mix, (ca, cb) in (("mix e=0,k=0 + e=1,k=1", ("mono e=0.0 k=0.0", "mono e=1.0 k=1.0")),
                          ("mix e=1,k=0 + e=0,k=1", ("mono e=1.0 k=0.0", "mono e=0.0 k=1.0"))):
        print("   %s   against   %s and %s" % (mix, ca.replace("mono ", ""), cb.replace("mono ", "")))
        for k in PERT + ("vi",):
            f = (lambda rs: col(rs, "vi")) if k == "vi" else (lambda rs, k=k: col(rs, "profile", k))
            m, a, b = f(by[mix]), f(by[ca]), f(by[cb])
            common = sorted(set(m) & set(a) & set(b))
            d = np.array([m[s] - 0.5 * (a[s] + b[s]) for s in common], float)
            if len(d) < 2:
                print("     %-7s n=%d" % (k, len(d)))
                continue
            t = fx.signflip_test(d, "two-sided")
            print("     %-7s n=%-3d %+8.3f (SE %.3f)  p=%.3g" % (k, t["n"], t["mean"], t["se"], t["p"]))

    print("\n3. First loops with traits drawn at random, the three kinds of birth (a first look, not the test).")
    print("   %-16s %6s %9s %7s %7s %7s | %-27s | %s" % ("kind", "alive", "lifetime", "births", "links", "n@fork", "trait variance at tick 1 / fork / end (early, linking)",
                                                      "possible parents at birth (1, 2, 3, 4)"))
    rnd = [c for c in by if c.startswith("random")]
    for c in rnd:
        rs = by[c]
        a = np.mean([r["alive"] for r in rs])
        lt, bi, li = np.mean([r["lifetime"] for r in rs]), np.mean([r["births"] for r in rs]), np.mean([r["links"] for r in rs])
        nf = np.mean([r["n_at_fork"] for r in rs if r["n_at_fork"] > 0] or [float("nan")])

        def var_at(key, k):
            v = [r[key][k][1] for r in rs if np.isfinite(r[key][k][1])]
            return float(np.mean(v)) if v else float("nan")
        co = np.sum([r["co_hist"] for r in rs], axis=0)
        print("   %-16s %6.2f %9.0f %7.1f %7.1f %7.1f | %.3f,%.3f / %.3f,%.3f / %.3f,%.3f   | %s" % (
            c.replace("random ", ""), a, lt, bi, li, nf, var_at("log_start", 0), var_at("log_start", 1), var_at("log_fork", 0), var_at("log_fork", 1),
            var_at("log_end", 0), var_at("log_end", 1), " ".join("%d" % x for x in co[1:])))
    print("   viability, share of forks alive at T (mean and SE over seeds):")
    print("   %-16s %s | %-14s" % ("kind", " ".join("%-12s" % k for k in PERT), "vi"))
    for c in rnd:
        rs = by[c]
        cells = []
        for k in PERT:
            m, se, n = prof(rs, k)
            cells.append("%.3f (%.3f)" % (m, se))
        vi = mean_se(col(rs, "vi"))
        print("   %-16s %s | %.3f (%.3f)  n=%d" % (c.replace("random ", ""), " ".join("%-12s" % x for x in cells), vi[0], vi[1], vi[2]))
    print("   paired differences between kinds (development seeds; descriptive, two-sided sign-flip):")
    for a, b in (("several", "copy"), ("one", "copy"), ("several", "one")):
        for k in PERT + ("vi",):
            f = (lambda rs: col(rs, "vi")) if k == "vi" else (lambda rs, k=k: col(rs, "profile", k))
            d = paired(f(by["random " + a]), f(by["random " + b]))
            if len(d) < 2:
                continue
            t = fx.signflip_test(d, "two-sided")
            print("     %-8s minus %-8s %-7s n=%-3d %+8.3f (SE %.3f)  p=%.3g" % (a, b, k, t["n"], t["mean"], t["se"], t["p"]))
        d = paired(col(by["random " + a], "n_at_fork"), col(by["random " + b], "n_at_fork"))
        if len(d) > 1:
            t = fx.signflip_test(d, "two-sided")
            print("     %-8s minus %-8s %-7s n=%-3d %+8.3f (SE %.3f)  p=%.3g" % (a, b, "size", t["n"], t["mean"], t["se"], t["p"]))
        d = paired(col(by["random " + a], "alive"), col(by["random " + b], "alive"))
        if len(d) > 1:
            t = fx.signflip_test(d, "two-sided")
            print("     %-8s minus %-8s %-7s n=%-3d %+8.3f (SE %.3f)  p=%.3g" % (a, b, "alive@T", t["n"], t["mean"], t["se"], t["p"]))

    print("\n4. Do the traits matter at all? The first loops' mean traits are drawn at random, so across seeds they are an experiment: the viability index of a run")
    print("   regressed on the mean early and the mean linking of its eight first loops (per 0.1 of the trait) and on the number of loops at the fork tick (per 5).")
    print("   Ordinary least squares, in the runs with a loop alive at the fork tick; descriptive.")
    for c in rnd:
        rs = [r for r in by[c] if "vi" in r]
        if len(rs) < 10:
            continue
        y = np.array([r["vi"] for r in rs], float)
        X = np.column_stack([[r["log_start"][0][0] for r in rs], [r["log_start"][1][0] for r in rs], [r["n_at_fork"] for r in rs]]).astype(float)
        A = np.column_stack([np.ones(len(y)), X])
        beta, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ beta
        dof = len(y) - A.shape[1]
        cov = (res @ res / dof) * np.linalg.inv(A.T @ A)
        se = np.sqrt(np.diag(cov))
        sc = (0.1, 0.1, 5.0)
        print("   %-16s n=%-3d R2=%.3f  early %+.4f (SE %.4f)  linking %+.4f (SE %.4f)  size %+.4f (SE %.4f)" % (
            c.replace("random ", ""), len(y), 1 - (res @ res) / ((y - y.mean()) @ (y - y.mean())),
            beta[1] * sc[0], se[1] * sc[0], beta[2] * sc[1], se[2] * sc[1], beta[3] * sc[2], se[3] * sc[2]))
    print("   For comparison, the spread of the nine monomorphic pairs on the index (section 1): from %.3f to %.3f." % (
        min(cell_prof[c]["vi"][0] for c in mono), max(cell_prof[c]["vi"][0] for c in mono)))


if __name__ == "__main__":
    if "--report-only" in sys.argv:
        report()
    else:
        m = run_all()
        print("done in %.0f s" % m["seconds"])
        report()
