"""FLOW-1 stage 0: the development probe. DEVELOPMENT ONLY: nothing here is registered, sealed or evidence for a claim.

It runs the arms over development seeds, records the measures of flow1_measures.py, and writes a JSON file under dev/. It refuses any
seed outside DEV_SEEDS, so a development look cannot be mistaken for, or contaminate, a registered run (which must use seeds outside
this range).

Old sweeps (grids A to F, format 1)
  python3 flow1_probe.py sweep GRID --seeds 6 --T 3000 --out dev/sweep_GRID.json
  python3 flow1_probe.py show|report|size|contrasts ...          (files written before the arms changed are relabelled on reading: the
                                                                 S of those files is the permutation arm, called P now)
The second version (format 2): geography, cascade, S at uniform sites, lifetime as the outcome, the viability index
  python3 flow1_probe.py select  --out dev/frozen_params.json      the pre-declared rule SR-1 (below), on selection seeds only
  python3 flow1_probe.py primary --out dev/primary.json            the frozen setting on check seeds (disjoint from the selection seeds)
  python3 flow1_probe.py primary-report dev/primary.json           P1, P2, the viability index, the class mix, the G5 gate
  python3 flow1_probe.py g5gate dev/primary.json

Selection rule SR-1, written down before any arm was run on a substrate with geography or a cascade. The fixed parameters are in SR1.
  1. geo     the smallest value of SR1["geo_grid"] at which the median, over the substrate seeds, of the event density in the hot rows
             over that in the cold rows is at least SR1["hot_cold_min"] (substrate only: no loop and no arm is run);
  2. cascade the smallest value of SR1["cascade_grid"], at that geo, at which the median share of events following a breakdown at a
             neighbouring cell on the previous tick exceeds the time-shuffled share by at least SR1["follow_excess_min"], with
             4 * cascade at most SR1["branching_max"] (substrate only);
  3. supply  among n_in x ambient in SR1["supply_grid"], at that geo and cascade, the setting at which arm R alone has a loop alive at
             the horizon in the share of selection seeds closest to SR1["alive_target"], provided it lies in SR1["alive_range"]
             (ties: lower ambient, then lower n_in). Neither N nor S is run in this step, so no R-S or R-N contrast enters the choice.
If a step finds no setting the selection stops and says so: the grid is not widened by the script. The frozen parameters are then used
on check seeds that are not selection seeds. Paired differences printed here are descriptive: they are not evidence of anything.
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
FORMAT = 2


def seed_list(n, start=700001):
    seeds = list(range(start, start + n))
    bad = [s for s in seeds if s not in DEV_SEEDS]
    if bad:
        raise SystemExit("refusing seeds outside the development range: %r" % bad[:3])
    return seeds


def load(path):
    """Read a probe file. Files written before the arms changed (no format, or format 1) have an S that is the permutation arm: it is
    relabelled P here so that no analysis can mistake it for the uniform-sites S."""
    data = json.load(open(path))
    if data["meta"].get("format", 1) < 2:
        for r in data["rows"]:
            if r["arm"] == "S":
                r["arm"] = "P"
        data["meta"]["relabelled_S_to_P"] = True
    return data


def arms_in(rows_or_dict):
    present = {r["arm"] for r in rows_or_dict} if isinstance(rows_or_dict, list) else set(rows_or_dict)
    return [a for a in fm.ALL_ARMS if a in present]


# ---------------------------------------------------------------------------------------------------------------------------
# one seed, and a sweep of settings
# ---------------------------------------------------------------------------------------------------------------------------

def evaluate(task):
    name, params, seed, window, fork, arms = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    sub = fm.make_substrate(p, seed)
    rows = []
    for arm in arms:
        fork_at = (p.T - fork[0]) if (fork and arm != "P") else None            # the permutation arm is a diagnostic: no forks
        r = fm.run_arm(sub, arm, fork_at=fork_at, m=(fork[1] if fork else 4))
        row = fx.run_measures(r, sub, window=window)
        row["setting"] = name
        row["n_unmoved"] = sub.n_unmoved
        if arm == "R" and p.T > 1000:                                              # the series the G5 gate is applied to
            alive_throughout = bool((r.series["n_alive"][-1000:] > 0).all())
            ser = fx.first_difference_series(r.series["total_store"]) if alive_throughout else None
            row["g5_series"] = None if ser is None else ser.tolist()
        rows.append(row)
    return rows


def sweep(settings, seeds, window, out, workers=WORKERS, fork=None, arms=fm.ARMS):
    tasks = [(name, params, s, window, fork, tuple(arms)) for name, params in settings.items() for s in seeds]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for part in ex.map(evaluate, tasks, chunksize=1):
            rows.extend(part)
    meta = {"settings": settings, "seeds": [seeds[0], seeds[-1], len(seeds)], "window": window, "seconds": round(time.time() - t0, 1),
            "dev_only": True, "numpy": np.__version__, "format": FORMAT, "fork": fork, "arms": list(arms)}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump({"meta": meta, "rows": rows}, f)
    return meta, rows


# ---------------------------------------------------------------------------------------------------------------------------
# summaries of the old sweeps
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
        for other in ("N", "S", "P"):
            if "R" in arms and other in arms:
                entry["R-" + other] = {k: paired(arms["R"], arms[other], k) for k in ("alive", "mean_alive_window", "uptake")}
        out[name] = entry
    return out


def show(path):
    data = load(path)
    summ = summarise(data["rows"])
    note = "  (S of this file is the permutation arm, shown as P)" if data["meta"].get("relabelled_S_to_P") else ""
    print("DEVELOPMENT ONLY  seeds %s  window %s  %ss%s" % (data["meta"]["seeds"], data["meta"]["window"], data["meta"]["seconds"], note))
    for name, e in summ.items():
        cells = []
        for arm in arms_in(e):
            a = e[arm]
            cells.append("%s %2d/%d n=%5.1f up=%6.0f L=%5.1f B=%5.1f A=%s" % (
                arm, a["alive"], a["n"], a["mean_alive_window"], a["uptake"], a["links"], a["births"],
                "-" if a["reach_A"] is None else "%.1f" % a["reach_A"]))
        diff = ""
        other = "R-S" if "R-S" in e else ("R-P" if "R-P" in e else None)
        if other and "R-N" in e:
            rs, rn = e[other], e["R-N"]
            diff = "  | %s n %+5.2f(%.2f) up %+6.0f(%.0f)   R-N n %+5.2f(%.2f)" % (
                other, rs["mean_alive_window"][0], rs["mean_alive_window"][1], rs["uptake"][0], rs["uptake"][1],
                rn["mean_alive_window"][0], rn["mean_alive_window"][1])
        print(name.ljust(26), " | ".join(cells), diff)


def report(path, cg="A"):
    """Class rates under PROPOSED thresholds (from the pooled surviving null-arm runs) on the older reachable-states classes. These
    are diagnostics now: the capture-versus-creative claim rests on the viability index (primary-report)."""
    data = load(path)
    rows = data["rows"]
    null = [r for r in rows if r["arm"] == "N" and r["alive"]]
    th = fx.suggest_thresholds([r["reach_" + cg] for r in null], [r["dom_" + cg] for r in null])
    print("DEVELOPMENT ONLY. Coarse-graining %s. Proposed thresholds from %d surviving N runs: tau=%s delta=%s (proposals, not frozen)" % (
        cg, th["n_null"], None if th["tau"] is None else round(th["tau"], 2), None if th["delta"] is None else round(th["delta"], 2)))
    if th["tau"] is None:
        return th
    for name, arms in _by(rows).items():
        line = [name.ljust(20)]
        for arm in arms_in(arms):
            v = list(arms[arm].values())
            cls = [fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) for r in v]
            ext = [r["extinct_at"] for r in v if r["extinct_at"] is not None]
            line.append("%s pos %2d cap %2d mar %2d ext %2d%s" % (
                arm, cls.count("positive"), cls.count("capture"), cls.count("marginal"), cls.count("extinct"),
                (" (ext@ med %d, max %d)" % (np.median(ext), max(ext))) if ext else ""))
        print("  ".join(line))
        for a, b in (("R", "N"), ("R", "S"), ("R", "P")):
            if a not in arms or b not in arms:
                continue
            ca = {s: fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) == "positive" for s, r in arms[a].items()}
            cb = {s: fx.classify(r["alive"], r["reach_" + cg], r["dom_" + cg], th["tau"], th["delta"]) == "positive" for s, r in arms[b].items()}
            x = sum(1 for s in ca if ca[s] and not cb[s])
            y = sum(1 for s in ca if cb[s] and not ca[s])
            print("      positive, %s vs %s: %s-only %d, %s-only %d (of %d seeds)" % (a, b, a, x, b, y, len(ca)))
    return th


def size_report(path):
    """Is reachable states only a proxy for population size? Rank correlation with the mean number of loops among the surviving runs,
    and the mean under coarse-graining A within bands of population size."""
    data = load(path)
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


def lifetime_of(row, T):
    """The run's lifetime, from the stored value or (files before it was stored) from the extinction tick."""
    return row["lifetime"] if "lifetime" in row else (T if row["extinct_at"] is None else row["extinct_at"])


def contrast_report(paths, z_min=2.0):
    """Paired R-minus-comparison contrasts (mean loops, and uptake) per setting: how many lie beyond z_min standard errors, and which.
    The comparison is S where the file has it and P (the permutation arm) where it was relabelled. Descriptive."""
    total = np.zeros(6, int)
    for path in paths:
        data = load(path)
        zs, hits = [], []
        life = np.zeros(6, int)                      # settings where R's mean lifetime is above / equal to / below N's, then the comparison's
        other = "S" if any(r["arm"] == "S" for r in data["rows"]) else "P"
        for setting, arms in _by(data["rows"]).items():
            for key in ("mean_alive_window", "uptake"):
                m, se = paired(arms["R"], arms[other], key)
                if se == se and se > 0:
                    zs.append(abs(m / se))
                    if abs(m / se) > z_min:
                        hits.append("%s  %s  R-%s %+.1f  (z %+.2f)" % (setting, key, other, m, m / se))
            T = data["meta"]["settings"][setting]["T"]
            mean_life = {a: np.mean([lifetime_of(r, T) for r in arms[a].values()]) for a in ("R", "N", other)}
            for k, o in ((0, "N"), (3, other)):
                life[k + (0 if mean_life["R"] > mean_life[o] else 1 if mean_life["R"] == mean_life[o] else 2)] += 1
        total += life
        print("%s: %d usable contrasts over %d seeds, %d beyond %g SE, mean |z| %.2f   (comparison arm %s)" % (
            os.path.basename(path), len(zs), data["meta"]["seeds"][2], len(hits), z_min, np.mean(zs), other))
        for h in hits:
            print("    " + h)
        print("    mean lifetime (censored at T), settings with R above / equal / below:  N %d/%d/%d   %s %d/%d/%d" % (
            life[0], life[1], life[2], other, life[3], life[4], life[5]))
    if len(paths) > 1:
        print("all files: mean lifetime, settings with R above / equal / below:  N %d/%d/%d   comparison arm %d/%d/%d" % tuple(total))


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
    result = {"setting": setting, "n": len(seeds), "checkpoints": checkpoints, "alive": table, "dev_only": True, "format": FORMAT}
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
# grids of the old sweeps (each returns {setting name: Params kwargs})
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


# ---------------------------------------------------------------------------------------------------------------------------
# the pre-declared selection rule SR-1 (see the module docstring)
# ---------------------------------------------------------------------------------------------------------------------------

SR1 = {
    "version": "SR-1",
    "fixed": dict(L=8, e=10, max_level=5, init_level=2, b=0.25, gamma=1.0, rel_q=6, flow_decay=0.2, n0=8, s0=20, s_max=40, kappa=0.5,
                  m=1, body_q=0, link_on=True, s_link=16, link_cost=2, q_link=0.05, birth=True, s_div=30, birth_cost=2, s_child=10,
                  q_birth=0.02, T=6000),
    "reference_supply": dict(n_in=3, ambient=8),             # the supply at which the substrate criteria are read
    "geo_grid": (0.4, 0.6, 0.8), "hot_cold_min": 2.5,
    "cascade_grid": (0.05, 0.10, 0.15, 0.20, 0.25), "follow_excess_min": 0.15, "branching_max": 0.8,
    "supply_grid": {"n_in": (2, 3, 4), "ambient": (4, 8, 12, 16)}, "alive_range": (0.50, 0.85), "alive_target": 0.65,
    "substrate_seeds": (700001, 100), "supply_seeds": (700001, 60),            # (first seed, how many): selection seeds
    "check_seeds": (700501, 200),                                              # disjoint from the selection seeds
    "fork_h": 1000, "fork_reps": 4, "window": 500,
}


def _stats_task(task):
    params, seed = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    return fx.substrate_stats(fm.make_substrate(fm.Params(**params), seed))


def _alive_task(task):
    params, seed = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    return bool(fm.run_arm(fm.make_substrate(p, seed), "R").series["n_alive"][-1] > 0)


def choose_geo(medians, rule=SR1):
    """SR-1 step 1. medians: {str(geo): median hot:cold event density over the substrate seeds}. The smallest geo of the grid whose median
    reaches the minimum (the minimum itself counts), or None."""
    ok = [g for g in rule["geo_grid"] if str(g) in medians and medians[str(g)] >= rule["hot_cold_min"]]
    return min(ok) if ok else None


def choose_cascade(medians, rule=SR1):
    """SR-1 step 2. medians: {str(cascade): median follow excess}. The smallest cascade of the grid whose median reaches the minimum (the
    minimum itself counts), among those with 4 * cascade within the branching limit: a larger cascade is never chosen, whatever it
    measures. None when there is no such value."""
    ok = [c for c in rule["cascade_grid"]
          if str(c) in medians and medians[str(c)] >= rule["follow_excess_min"] and 4 * c <= rule["branching_max"] + 1e-12]
    return min(ok) if ok else None


def choose_supply(shares, rule=SR1):
    """SR-1 step 3. shares: {"n_in=<n> ambient=<a>": share of the selection seeds in which arm R has a loop alive at the horizon}. Among
    the settings whose share lies in the range (both ends count) the one closest to the target. Ties go to the lower ambient and then the
    lower n_in. A tie is a tie of the distances in exact arithmetic, so the distances are compared rounded to 9 places: 0.70 and 0.60
    are both 0.05 from 0.65, and rounding error in the subtraction must not decide between them (the first selection run did exactly
    that). Returns (n_in, ambient), or None when no setting lies in the range."""
    best = None
    for name, share in shares.items():
        n_in, amb = (int(part.split("=")[1]) for part in name.split())
        share = round(float(share), 9)
        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:
            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)
            if best is None or key < best:
                best = key
    return None if best is None else (best[2], best[1])


def select(out=None, workers=WORKERS, rule=SR1):
    t0 = time.time()
    base = dict(rule["fixed"], **rule["reference_supply"])
    s_seeds = seed_list(rule["substrate_seeds"][1], rule["substrate_seeds"][0])
    evidence = {"geo": {}, "cascade": {}, "supply": {}}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for g in rule["geo_grid"]:
            st = list(ex.map(_stats_task, [(dict(base, geo=g), s) for s in s_seeds], chunksize=4))
            evidence["geo"][str(g)] = float(np.median([x["hot_cold"] for x in st]))
        geo = choose_geo(evidence["geo"], rule)
        if geo is None:
            raise SystemExit("SR-1 step 1: no geo in %r gives a hot:cold event density of %g (medians %r); stopping, the grid is not widened here" % (
                rule["geo_grid"], rule["hot_cold_min"], evidence["geo"]))
        for c in rule["cascade_grid"]:
            if 4 * c > rule["branching_max"] + 1e-12:
                continue
            st = list(ex.map(_stats_task, [(dict(base, geo=geo, cascade=c), s) for s in s_seeds], chunksize=4))
            evidence["cascade"][str(c)] = float(np.median([x["follow_excess"] for x in st]))
        cascade = choose_cascade(evidence["cascade"], rule)
        if cascade is None:
            raise SystemExit("SR-1 step 2: no cascade in %r gives a follow excess of %g (medians %r); stopping" % (
                rule["cascade_grid"], rule["follow_excess_min"], evidence["cascade"]))
        a_seeds = seed_list(rule["supply_seeds"][1], rule["supply_seeds"][0])
        for n_in in rule["supply_grid"]["n_in"]:
            for amb in rule["supply_grid"]["ambient"]:
                params = dict(rule["fixed"], geo=geo, cascade=cascade, n_in=n_in, ambient=amb)
                alive = list(ex.map(_alive_task, [(params, s) for s in a_seeds], chunksize=2))
                evidence["supply"]["n_in=%d ambient=%d" % (n_in, amb)] = float(np.mean(alive))
        supply = choose_supply(evidence["supply"], rule)
        if supply is None:
            raise SystemExit("SR-1 step 3: no supply setting has R alive in %r of selection seeds (shares %r); stopping" % (
                rule["alive_range"], evidence["supply"]))
    record = {"rule": rule["version"], "dev_only": True, "params": dict(rule["fixed"], geo=geo, cascade=cascade, n_in=supply[0], ambient=supply[1]),
              "chosen": {"geo": geo, "cascade": cascade, "n_in": supply[0], "ambient": supply[1]}, "evidence": evidence,
              "check_seeds": list(rule["check_seeds"]), "fork_h": rule["fork_h"], "fork_reps": rule["fork_reps"], "window": rule["window"],
              "rule_text": {k: v for k, v in rule.items() if k != "fixed"}, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump(record, f, indent=1)
    return record


def primary(frozen_path, out=None, workers=WORKERS, seeds=None, start=None):
    rec = json.load(open(frozen_path))
    again = {"geo": choose_geo(rec["evidence"]["geo"]), "cascade": choose_cascade(rec["evidence"]["cascade"])}
    again["n_in"], again["ambient"] = choose_supply(rec["evidence"]["supply"]) or (None, None)
    if again != rec["chosen"] or any(rec["params"][k] != rec["chosen"][k] for k in again):
        raise SystemExit("refusing: the frozen setting %r is not what SR-1 gives from the evidence stored with it (%r)" % (rec["chosen"], again))
    n = seeds or rec["check_seeds"][1]
    first = start or rec["check_seeds"][0]
    sel = set(range(SR1["substrate_seeds"][0], SR1["substrate_seeds"][0] + SR1["substrate_seeds"][1])) | set(
        range(SR1["supply_seeds"][0], SR1["supply_seeds"][0] + SR1["supply_seeds"][1]))
    chosen = seed_list(n, first)
    if sel & set(chosen):
        raise SystemExit("refusing: the check seeds overlap the selection seeds (%d of them)" % len(sel & set(chosen)))
    return sweep({"frozen": rec["params"]}, chosen, rec["window"], out, workers, fork=(rec["fork_h"], rec["fork_reps"]), arms=fm.ALL_ARMS)


# ---------------------------------------------------------------------------------------------------------------------------
# the report on a primary run
# ---------------------------------------------------------------------------------------------------------------------------

def primary_report(path, tau_q=0.90, min_null=20):
    data = load(path)
    rows = data["rows"]
    by = {a: {r["seed"]: r for r in rows if r["arm"] == a} for a in arms_in(rows)}
    T = data["meta"]["settings"]["frozen"]["T"]
    seeds = sorted(set.intersection(*(set(v) for v in by.values())))
    print("DEVELOPMENT ONLY. %d check seeds %s, T=%d, forks at %d (h=%s, %s replicates); nothing here is registered" % (
        len(seeds), data["meta"]["seeds"][:2], T, T - data["meta"]["fork"][0], data["meta"]["fork"][0], data["meta"]["fork"][1]))
    print("setting:", json.dumps({k: v for k, v in data["meta"]["settings"]["frozen"].items() if k in ("geo", "cascade", "n_in", "ambient")}))
    print("\nlifetime (ticks, censored at T), loops alive at T")
    for a, v in by.items():
        lt = np.array([lifetime_of(v[s], T) for s in seeds])
        print("  %s  mean lifetime %7.1f  alive at T %3d of %d" % (a, lt.mean(), sum(v[s]["alive"] for s in seeds), len(seeds)))
    life = {a: np.array([lifetime_of(v[s], T) for s in seeds], float) for a, v in by.items()}
    p1 = fx.signflip_test(life["R"] - life["N"], "greater")
    p2 = fx.signflip_test(life["R"] - life["S"], "two-sided")
    pp = fx.signflip_test(life["R"] - life["P"], "two-sided")
    print("\nP1  R minus N on lifetime, one-sided : mean %+8.1f (SE %.1f)  R longer in %d, shorter in %d of %d   p = %.4g" % (
        p1["mean"], p1["se"], p1["positive"], p1["negative"], p1["n"], p1["p"]))
    print("P2  R minus S on lifetime, two-sided : mean %+8.1f (SE %.1f)  R longer in %d, shorter in %d of %d   p = %.4g" % (
        p2["mean"], p2["se"], p2["positive"], p2["negative"], p2["n"], p2["p"]))
    print("    R minus P (the permutation arm, a diagnostic): mean %+8.1f (SE %.1f)  R longer in %d, shorter in %d   p = %.4g" % (
        pp["mean"], pp["se"], pp["positive"], pp["negative"], pp["p"]))
    print("    (descriptive: the selection used R alone, on other seeds, but these are still development seeds)")
    # ---- viability
    print("\nviability index, runs with a loop alive at the fork tick")
    vi = {}
    for a in ("R", "N", "S"):
        rs = [by[a][s] for s in seeds if "vi" in by[a][s]]
        vi[a] = rs
        if not rs:
            print("  %s  none alive at the fork tick" % a)
            continue
        prof = {k: np.mean([r["vi_profile"][k] for r in rs]) for k in fm.PERTURBATIONS}
        print("  %s  n=%3d  VI mean %.3f  base %.3f  breadth mean %.2f   profile %s" % (
            a, len(rs), np.mean([r["vi"] for r in rs]), np.mean([r["vi_base"] for r in rs]), np.mean([r["vi_breadth"] for r in rs]),
            " ".join("%s %.2f" % (k, prof[k]) for k in fm.PERTURBATIONS)))
    both = [s for s in seeds if "vi" in by["R"][s] and "vi" in by["S"][s]]
    if len(both) >= 2:
        for label, key in (("VI", None), ("shift (place)", "shift"), ("thin (quantity)", "thin"), ("cull", "cull"), ("starve", "starve")):
            d = [by["R"][s]["vi"] - by["S"][s]["vi"] if key is None else by["R"][s]["vi_profile"][key] - by["S"][s]["vi_profile"][key] for s in both]
            t = fx.signflip_test(d, "two-sided")
            print("  R minus S, %-16s over %3d seeds with both alive at the fork tick: mean %+.3f (SE %.3f)  p = %.4g" % (
                label, len(both), t["mean"], t["se"], t["p"]))
        print("  (equal supply in R and S: this contrast is not an abundance effect. R minus N is not shown as a viability contrast: R has more supply.)")
    # ---- size
    allr = [r for a in ("R", "S", "N") for r in vi.get(a, [])]
    if len(allr) >= 10:
        print("\n  rank correlation of VI with the number of loops at the fork tick, all arms pooled: %.2f (%d runs)" % (
            fx.rank_correlation([r["vi"] for r in allr], [r["n_alive_t0"] for r in allr]), len(allr)))
    # ---- classes
    null_vi = [r["vi"] for r in vi.get("N", []) if r["alive"]]
    tau, n_null = fx.suggest_tau_v(null_vi, tau_q)
    print("\nclass mix among the runs with a loop alive at the horizon (creative: VI >= tau_v)")
    if tau is None or n_null < min_null:
        print("  no proposal for tau_v: %d surviving N runs with a viability index (at least %d are needed to propose a high quantile)" % (n_null, min_null))
        for a in ("R", "S"):
            q = [r["vi"] for r in vi.get(a, []) if r["alive"]]
            if q:
                print("  %s survivors: VI quartiles %s (n=%d)" % (a, np.round(np.quantile(q, [0.25, 0.5, 0.75]), 3).tolist(), len(q)))
    else:
        print("  tau_v proposed at the %.0f%% quantile of %d surviving N runs: %.3f" % (100 * tau_q, n_null, tau))
        for a in ("R", "S", "N"):
            cls = [fx.classify_v(r["alive"], r["vi"], tau) for r in vi.get(a, [])]
            print("  %s  creative %3d  captured %3d  (of %d with a loop alive at the fork tick, and %d alive at T)" % (
                a, cls.count("creative"), cls.count("captured"), len(cls), sum(r["alive"] for r in vi.get(a, []))))
    # ---- G5
    g = g5_from_rows(rows)
    print("\nG5 gate (first differences of the total store, window 1000, lag 3, q=%.1f; at least %d of %d planted, at most %d of %d noise)" % (
        fx.G5_PLANTED, fx.G5_X, fx.G5_N, fx.G5_Y, fx.G5_N))
    if g["evaluated"]:
        print("  planted flagged %d of %d, noise flagged %d of %d -> %s" % (g["planted"], g["n"], g["noise"], g["n"], "PASS" if g["passed"] else "FAIL"))
    else:
        print("  not evaluated: %d usable R series (a loop alive throughout the window, differences not constant), %d are needed" % (g["n_usable"], g["n"]))
    return {"p1": p1, "p2": p2, "g5": g}


def g5_from_rows(rows):
    series = [r.get("g5_series") for r in rows if r["arm"] == "R"]
    return fx.g5_gate([np.asarray(s) if s is not None else None for s in series])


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
    se = sub.add_parser("select")
    se.add_argument("--out", default=os.path.join(HERE, "dev", "frozen_params.json"))
    pr = sub.add_parser("primary")
    pr.add_argument("--frozen", default=os.path.join(HERE, "dev", "frozen_params.json"))
    pr.add_argument("--out", default=os.path.join(HERE, "dev", "primary.json"))
    pr.add_argument("--seeds", type=int, default=None)
    pr.add_argument("--start", type=int, default=None)
    pp = sub.add_parser("primary-report")
    pp.add_argument("path")
    gg = sub.add_parser("g5gate")
    gg.add_argument("path")
    a = ap.parse_args(argv)
    if a.cmd == "sweep":
        settings = GRIDS[a.grid](a.T)
        meta, rows = sweep(settings, seed_list(a.seeds, a.start), a.window, a.out)
        print("DEVELOPMENT ONLY: %d settings x %d seeds x %d arms in %.1fs" % (len(settings), a.seeds, len(fm.ARMS), meta["seconds"]))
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
    elif a.cmd == "select":
        rec = select(a.out)
        print("DEVELOPMENT ONLY. SR-1 chose", json.dumps(rec["chosen"]), "in %.0fs" % rec["seconds"])
        print(json.dumps(rec["evidence"], indent=1))
    elif a.cmd == "primary":
        meta, rows = primary(a.frozen, a.out, seeds=a.seeds, start=a.start)
        print("DEVELOPMENT ONLY: %d seeds x %d arms in %.0fs -> %s" % (meta["seeds"][2], len(meta["arms"]), meta["seconds"], a.out))
    elif a.cmd == "primary-report":
        primary_report(a.path)
    elif a.cmd == "g5gate":
        print(json.dumps(g5_from_rows(load(a.path)["rows"])))
    else:
        show(a.path)


if __name__ == "__main__":
    main()
