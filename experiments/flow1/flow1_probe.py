"""FLOW-1 stage 0: the development probe. DEVELOPMENT ONLY: nothing here is registered, sealed or evidence for a claim.

It runs the three arms over development seeds at each of a set of parameter settings, records the measures of flow1_measures.py, and
writes a JSON file under dev/. It refuses any seed outside DEV_SEEDS, so a development look cannot be mistaken for, or contaminate,
a registered run (which must use seeds outside this range).

  python3 flow1_probe.py sweep GRID --seeds 6 --T 3000 --out dev/sweep_GRID.json
  python3 flow1_probe.py show dev/sweep_GRID.json

Paired differences printed by `show` are descriptive: the parameters are being chosen by looking at these same seeds, so no p-value
from this file is evidence of anything.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_measures as fx                   # noqa: E402
import flow1_model as fm                      # noqa: E402

DEV_SEEDS = range(700001, 701000)             # development seeds; a registered run uses none of these
WORKERS = 4


def seed_list(n, start=700001):
    seeds = list(range(start, start + n))
    bad = [s for s in seeds if s not in DEV_SEEDS]
    if bad:
        raise SystemExit("refusing seeds outside the development range: %r" % bad[:3])
    return seeds


def evaluate(task):
    name, params, seed, window = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    sub = fm.make_substrate(p, seed)
    rows = []
    for arm in fm.ARMS:
        r = fm.run_arm(sub, arm)
        row = fx.run_measures(r, sub, window=window)
        row["setting"] = name
        row["n_unmoved"] = sub.n_unmoved
        rows.append(row)
    return rows


def sweep(settings, seeds, window, out, workers=WORKERS):
    tasks = [(name, params, s, window) for name, params in settings.items() for s in seeds]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for part in ex.map(evaluate, tasks, chunksize=1):
            rows.extend(part)
    meta = {"settings": settings, "seeds": [seeds[0], seeds[-1], len(seeds)], "window": window, "seconds": round(time.time() - t0, 1),
            "dev_only": True, "numpy": np.__version__}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump({"meta": meta, "rows": rows}, f)
    return meta, rows


# ---------------------------------------------------------------------------------------------------------------------------
# summaries
# ---------------------------------------------------------------------------------------------------------------------------

def _by(rows):
    d = {}
    for r in rows:
        d.setdefault(r["setting"], {}).setdefault(r["arm"], {})[r["seed"]] = r
    return d


def paired(rows_a, rows_b, key):
    seeds = sorted(set(rows_a) & set(rows_b))
    d = np.array([float(rows_a[s][key]) - float(rows_b[s][key]) for s in seeds])
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float("nan")
    return float(d.mean()), float(se)


def summarise(rows):
    out = {}
    for name, arms in _by(rows).items():
        entry = {}
        for arm, byseed in arms.items():
            v = list(byseed.values())
            alive = [r for r in v if r["alive"]]
            entry[arm] = {
                "n": len(v), "alive": sum(r["alive"] for r in v),
                "mean_alive_window": float(np.mean([r["mean_alive_window"] for r in v])),
                "uptake": float(np.mean([r["uptake"] for r in v])),
                "links": float(np.mean([r["links_formed"] for r in v])),
                "births": float(np.mean([r["births"] for r in v])),
                "reach_A": float(np.mean([r["reach_A"] for r in alive])) if alive else None,
                "dom_A": float(np.mean([r["dom_A"] for r in alive])) if alive else None,
            }
        if "R" in arms and "N" in arms and "S" in arms:
            entry["R-N"] = {k: paired(arms["R"], arms["N"], k) for k in ("alive", "mean_alive_window", "uptake")}
            entry["R-S"] = {k: paired(arms["R"], arms["S"], k) for k in ("alive", "mean_alive_window", "uptake")}
        out[name] = entry
    return out


def show(path):
    data = json.load(open(path))
    summ = summarise(data["rows"])
    print("DEVELOPMENT ONLY  seeds %s  window %s  %ss" % (data["meta"]["seeds"], data["meta"]["window"], data["meta"]["seconds"]))
    for name, e in summ.items():
        cells = []
        for arm in fm.ARMS:
            a = e[arm]
            cells.append("%s %2d/%d n=%5.1f up=%6.0f L=%5.1f B=%5.1f A=%s" % (
                arm, a["alive"], a["n"], a["mean_alive_window"], a["uptake"], a["links"], a["births"],
                "-" if a["reach_A"] is None else "%.1f" % a["reach_A"]))
        diff = ""
        if "R-S" in e:
            rs, rn = e["R-S"], e["R-N"]
            diff = "  | R-S n %+5.2f(%.2f) up %+6.0f(%.0f)   R-N n %+5.2f(%.2f)" % (
                rs["mean_alive_window"][0], rs["mean_alive_window"][1], rs["uptake"][0], rs["uptake"][1],
                rn["mean_alive_window"][0], rn["mean_alive_window"][1])
        print(name.ljust(26), " | ".join(cells), diff)


def report(path, cg="A"):
    """Class rates under PROPOSED thresholds (from the pooled surviving null-arm runs), extinction times, and descriptive paired counts."""
    data = json.load(open(path))
    rows = data["rows"]
    null = [r for r in rows if r["arm"] == "N" and r["alive"]]
    th = fx.suggest_thresholds([r["reach_" + cg] for r in null], [r["dom_" + cg] for r in null])
    print("DEVELOPMENT ONLY. Coarse-graining %s. Proposed thresholds from %d surviving N runs: tau=%s delta=%s (proposals, not frozen)" % (
        cg, th["n_null"], None if th["tau"] is None else round(th["tau"], 2), None if th["delta"] is None else round(th["delta"], 2)))
    if th["tau"] is None:
        return th
    for name, arms in _by(rows).items():
        line = [name.ljust(20)]
        for arm in fm.ARMS:
            v = list(arms[arm].values())
            cls = [fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) for r in v]
            ext = [r["extinct_at"] for r in v if r["extinct_at"] is not None]
            line.append("%s pos %2d cap %2d mar %2d ext %2d%s" % (
                arm, cls.count("positive"), cls.count("capture"), cls.count("marginal"), cls.count("extinct"),
                (" (ext@ med %d, max %d)" % (np.median(ext), max(ext))) if ext else ""))
        print("  ".join(line))
        for a, b in (("R", "N"), ("R", "S")):
            ca = {s: fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) == "positive" for s, r in arms[a].items()}
            cb = {s: fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) == "positive" for s, r in arms[b].items()}
            x = sum(1 for s in ca if ca[s] and not cb[s])
            y = sum(1 for s in ca if cb[s] and not ca[s])
            print("      positive, %s vs %s: %s-only %d, %s-only %d (of %d seeds)" % (a, b, a, x, b, y, len(ca)))
    return th


def size_report(path):
    """Is reachable states only a proxy for population size? Rank correlation with the mean number of loops among the surviving runs,
    and the mean under coarse-graining A within bands of population size."""
    data = json.load(open(path))
    rows = [r for r in data["rows"] if r["alive"]]
    print("DEVELOPMENT ONLY. %d surviving runs in %s" % (len(rows), os.path.basename(path)))
    full = sum(1 for r in rows if r["n_alive"] >= data["meta"]["settings"][r["setting"]]["n0"])
    reach = [r["reach_A"] for r in rows]
    print("  %d of them end with at least their starting number of loops; reachable states (A): median %.2f, maximum %.2f; births in all runs: %d" % (
        full, np.median(reach), max(reach), sum(r["births"] for r in data["rows"])))
    loops = [r["mean_alive_window"] for r in rows]
    for cg in fx.CGS:
        print("  coarse-graining %s: rank correlation of reachable states with mean loops = %.2f" % (
            cg, fx.rank_correlation([r["reach_" + cg] for r in rows], loops)))
    for lo, hi in ((0, 3), (3, 6), (6, 12), (12, 25), (25, float("inf"))):
        x = [r["reach_A"] for r in rows if lo <= r["mean_alive_window"] < hi]
        print("  A, mean loops in [%g, %g): %3d runs, mean reachable states %s" % (lo, hi, len(x), ("%.2f" % np.mean(x)) if x else "-"))


def contrast_report(paths, z_min=2.0):
    """Paired R-minus-S contrasts (mean loops, and uptake) per setting: how many lie beyond z_min standard errors, and which. Descriptive."""
    total = np.zeros(6, int)
    for path in paths:
        data = json.load(open(path))
        zs, hits = [], []
        life = np.zeros(6, int)                      # settings where R's mean lifetime is above / equal to / below N's, then S's
        for setting, arms in _by(data["rows"]).items():
            for key in ("mean_alive_window", "uptake"):
                m, se = paired(arms["R"], arms["S"], key)
                if se == se and se > 0:
                    zs.append(abs(m / se))
                    if abs(m / se) > z_min:
                        hits.append("%s  %s  R-S %+.1f  (z %+.2f)" % (setting, key, m, m / se))
            T = data["meta"]["settings"][setting]["T"]
            mean_life = {a: np.mean([T if r["extinct_at"] is None else r["extinct_at"] for r in arms[a].values()]) for a in fm.ARMS}
            for k, other in ((0, "N"), (3, "S")):
                life[k + (0 if mean_life["R"] > mean_life[other] else 1 if mean_life["R"] == mean_life[other] else 2)] += 1
        total += life
        print("%s: %d usable contrasts over %d seeds, %d beyond %g SE, mean |z| %.2f" % (
            os.path.basename(path), len(zs), data["meta"]["seeds"][2], len(hits), z_min, np.mean(zs)))
        for h in hits:
            print("    " + h)
        print("    mean lifetime (censored at T), settings with R above / equal / below:  N %d/%d/%d   S %d/%d/%d" % tuple(life))
    if len(paths) > 1:
        print("all files: mean lifetime, settings with R above / equal / below:  N %d/%d/%d   S %d/%d/%d" % tuple(total))


def _curve(task):
    name, params, seed, checkpoints = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    sub = fm.make_substrate(p, seed)
    out = {}
    for arm in fm.ARMS:
        n = fm.run_arm(sub, arm).series["n_alive"]
        out[arm] = [int(n[c - 1] > 0) for c in checkpoints]
    return seed, out


def survival(setting, seeds, T, checkpoints, out=None, workers=WORKERS):
    """Alive fraction at several horizons from one long run per seed and arm: does survival plateau, or keep falling?"""
    params = dict(GRIDS["E"](T))[setting]
    checkpoints = [c for c in checkpoints if c <= T]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_curve, [(setting, params, s, checkpoints) for s in seeds], chunksize=1))
    table = {arm: [sum(r[1][arm][i] for r in res) for i in range(len(checkpoints))] for arm in fm.ARMS}
    result = {"setting": setting, "n": len(seeds), "checkpoints": checkpoints, "alive": table, "dev_only": True}
    if out:
        with open(out, "w") as f:
            json.dump(result, f)
    return result


def g5(setting, seeds, q_list=(0.2, 0.4), window=500, lag=3, T=3000, difference=False):
    """Measure controls on model-derived series: the population's total-store series (4 quantile bins) in arm R, with a partner that
    copies it at `lag` with probability q (planted), or is the same series from another seed (the noise control)."""
    params = dict(GRIDS["E"](T))[setting]
    p = fm.Params(**params)
    series = []
    for s in seeds:
        sub = fm.make_substrate(p, s)
        r = fm.run_arm(sub, "R")
        y = r.series["total_store"][-window - 1:]
        y = np.diff(y) if difference else y[1:]
        alive_all = bool((r.series["n_alive"][-window:] > 0).all())
        series.append(np.digitize(y, np.quantile(y, [0.25, 0.5, 0.75])) if alive_all and y.std() > 0 else None)
    out = {"setting": setting, "difference": difference, "usable": sum(1 for x in series if x is not None), "of": len(series)}
    usable = [i for i, x in enumerate(series) if x is not None]
    rng = np.random.default_rng(1)
    for q in (0.0,) + tuple(q_list):
        flags = 0
        n = 0
        for i in usable:
            others = [j for j in usable if j != i]
            if not others:
                continue
            j = others[int(rng.integers(len(others)))]
            x = fx.plant_dependence(series[i], q, lag, rng, series[j])
            flags += fx.dependence_flag(x, series[i])["flagged"]
            n += 1
        out["q=%.1f" % q] = "%d/%d" % (flags, n)
    return out


# ---------------------------------------------------------------------------------------------------------------------------
# grids (each returns {setting name: Params kwargs})
# ---------------------------------------------------------------------------------------------------------------------------

def grid(base, **axes):
    names = list(axes)
    out = {}
    for combo in itertools.product(*(axes[n] for n in names)):
        kw = dict(base)
        kw.update(dict(zip(names, combo)))
        out["|".join("%s=%s" % (n, v) for n, v in zip(names, combo))] = kw
    return out


GRIDS = {
    # supply: the constant influx to the cells (n_in, which feeds the release) against the ambient flow every arm has; the note as written
    "A": lambda T: grid(dict(n0=10, T=T), n_in=[1, 2, 3, 4, 6], ambient=[0, 4, 8, 12, 16]),
    # revision R1: births on, so the population can renew and the macro-state can vary
    "B": lambda T: grid(dict(n0=6, T=T, birth=True, s_div=30, birth_cost=2, s_child=10), n_in=[2, 3, 4], ambient=[4, 8, 12], q_birth=[0.01, 0.03]),
    # does the release's origin matter? linear breakdown makes R and S the same process (the departure process of a linear queue is
    # Poisson); a steeper law or a cascade between neighbours breaks that
    # a non-trivial null: ambient high enough that the heat arm N can live, with births on
    "D": lambda T: grid(dict(n0=8, T=T, birth=True, s_div=30, birth_cost=2, s_child=10, q_birth=0.01), n_in=[1, 2, 3], ambient=[12, 16, 20, 24]),
    # the settings that looked fragile in sweeps B and D, to be looked at on more seeds and a longer horizon
    "E": lambda T: {
        "E1 n_in=1 amb=20": dict(n0=8, T=T, birth=True, q_birth=0.01, n_in=1, ambient=20),
        "E2 n_in=2 amb=20": dict(n0=8, T=T, birth=True, q_birth=0.01, n_in=2, ambient=20),
        "E3 n_in=2 amb=16": dict(n0=8, T=T, birth=True, q_birth=0.01, n_in=2, ambient=16),
        "E4 n_in=3 amb=24": dict(n0=8, T=T, birth=True, q_birth=0.01, n_in=3, ambient=24)},
    # can the origin of the release matter at a fragile setting? breakdown law (gamma) and neighbour cascade
    "F": lambda T: grid(dict(n0=8, T=T, birth=True, q_birth=0.01, n_in=2, ambient=16), gamma=[1.0, 3.0], cascade=[0.0, 0.2]),
    "C": lambda T: grid(dict(n0=10, T=T, n_in=2, ambient=8), gamma=[1.0, 2.0, 4.0], cascade=[0.0, 0.1, 0.3]),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sw = sub.add_parser("sweep")
    sw.add_argument("grid")
    sw.add_argument("--seeds", type=int, default=6)
    sw.add_argument("--start", type=int, default=700001)
    sw.add_argument("--T", type=int, default=3000)
    sw.add_argument("--window", type=int, default=500)
    sw.add_argument("--out", default=None)
    sh = sub.add_parser("show")
    sh.add_argument("path")
    rp = sub.add_parser("report")
    rp.add_argument("path")
    rp.add_argument("--cg", default="A")
    sv = sub.add_parser("survival")
    sv.add_argument("setting")
    sv.add_argument("--seeds", type=int, default=16)
    sv.add_argument("--start", type=int, default=700001)
    sv.add_argument("--T", type=int, default=24000)
    sv.add_argument("--out", default=None)
    sz = sub.add_parser("size")
    sz.add_argument("path")
    ct = sub.add_parser("contrasts")
    ct.add_argument("paths", nargs="+")
    g = sub.add_parser("g5")
    g.add_argument("setting")
    g.add_argument("--seeds", type=int, default=32)
    g.add_argument("--start", type=int, default=700001)
    g.add_argument("--T", type=int, default=3000)
    g.add_argument("--window", type=int, default=500)
    g.add_argument("--difference", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "sweep":
        settings = GRIDS[a.grid](a.T)
        meta, rows = sweep(settings, seed_list(a.seeds, a.start), a.window, a.out)
        print("DEVELOPMENT ONLY: %d settings x %d seeds x 3 arms in %.1fs" % (len(settings), a.seeds, meta["seconds"]))
        if a.out:
            show(a.out)
    elif a.cmd == "report":
        report(a.path, a.cg)
    elif a.cmd == "size":
        size_report(a.path)
    elif a.cmd == "contrasts":
        contrast_report(a.paths)
    elif a.cmd == "survival":
        print(json.dumps(survival(a.setting, seed_list(a.seeds, a.start), a.T, [1500, 3000, 6000, 9000, 12000, 18000, 24000, 36000], a.out)))
    elif a.cmd == "g5":
        print(json.dumps(g5(a.setting, seed_list(a.seeds, a.start), window=a.window, T=a.T, difference=a.difference)))
    else:
        show(a.path)


if __name__ == "__main__":
    main()
