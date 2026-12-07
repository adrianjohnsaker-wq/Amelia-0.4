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

The third version (format 3): R minus P as a third primary contrast, a second setting for P1, strengths calibrated to half-failure
  python3 flow1_probe.py select-p1 --out dev/frozen_p1.json            the pre-declared rule SR-2 (below), heat arm alone, selection seeds
  python3 flow1_probe.py calibrate dev/frozen_params.json --out dev/calibration_p2_setting.json     the pre-declared rule SR-3 (below)
  python3 flow1_probe.py calibrate dev/frozen_p1.json     --out dev/calibration_p1_setting.json
  python3 flow1_probe.py primary --frozen dev/frozen_params.json --calibration dev/calibration_p2_setting.json --out dev/primary_p2_setting.json
  python3 flow1_probe.py primary --frozen dev/frozen_p1.json     --calibration dev/calibration_p1_setting.json --out dev/primary_p1_setting.json
  python3 flow1_probe.py family dev/primary_p1_setting.json dev/primary_p2_setting.json     the three primary contrasts, Holm-adjusted
  python3 flow1_probe.py calibration-report dev/calibration_p2_setting.json                 the dose-response curves and the doses chosen

The entropy account in the primary report (format 4; 7 December 2026, an approved change of the reporting only)
  python3 flow1_probe.py primary --frozen dev/frozen_params.json --calibration dev/calibration_p2_setting.json --out dev/primary_p2_setting_v4.json
  python3 flow1_probe.py primary-report dev/primary_p2_setting_v4.json        the report now has a block on the entropy account of each arm
A row of a format-4 file also carries `account` (the entropy account of its run, `flow1_measures.run_account`: sigma, stock, omega, tau,
through, loop_share, capture, read over ticks `account_from` .. T-1) and `circulation` (the circulation of its substrate, which at
lam = 0 is the same for every arm). `account` is absent when the loops' recycling is on (the account's `through` is the loops'
dissipation only when it is off). Nothing that was recorded before changes: the runs are deterministic, so a file of format 4 repeats
every number of the file of format 3 made from the same setting, calibration and seeds, and adds these. A file of format 3 or earlier has
no account and the report says so; the files of earlier versions are never overwritten.

Selection rule SR-2 (the setting for P1), written down before any run at it. The heat arm N lives only at a supply richer than the grid
of SR-1 reaches, and there R is far from its limit, so P1 is read at a second setting that is everything SR-1 froze (the fixed
parameters, geo, cascade, n_in) except the ambient flow, chosen on the heat arm alone: among the values of SR2["ambient_grid"], the
one at which arm N has a loop alive at the horizon in the share of selection seeds closest to SR2["alive_target"], provided it lies in
SR2["alive_range"] (ties: the lower ambient). Neither R nor S is run in this step, so no contrast enters the choice. If no ambient lies
in the range the selection stops and says so: the grid is not widened by the script. The setting for P2, for R minus P and for the
viability profile stays the SR-1 setting; tau_v and the class mix are read at the SR-2 setting. R, N and S are run there (no P).

Calibration rule SR-3 (the strengths of the viability battery), written down before any run of it. The fixed battery of the second
version (cull, starve and thin at one half, shift at half the lattice) is replaced by doses at which half of the replicates fail. At a
setting, on selection seeds: the reference runs (SR3["reference"]: arms R and S pooled at the SR-1 setting, arm N at the SR-2 setting)
are taken to the fork tick, T minus h; every reference run with a loop alive then is forked, the frozen file's number of replicates at
every dose of SR3["grid"], for each of cull, starve and thin, and the share of replicates with a loop alive at the horizon is pooled
over the reference runs at each dose. The dose chosen for a kind is the one whose pooled share is closest to SR3["target"] (one half), provided
that share lies in SR3["range"] (ties: the lower dose); if none does the calibration stops and says so. Shift is not calibrated: a
displacement by half the lattice is the largest there is (a shift by the whole lattice moves nothing), and the heat arm cannot feel any.
The doses are then used at that setting for the forks of the primary run on check seeds, which are not selection seeds.
As first declared, the calibration stopped if a kind had no dose with a pooled share in SR3["range"]. It did so at the SR-1 setting, for
starve: stores cut to nothing (every store is at most 40 quanta, so a dose of 0.98 empties them) leave 78 in 100 replicates alive, so no
dose gets near half. Amendment A1 (made then, before any check seed was run at that setting; the stop file is kept as evidence) lets the
calibration go on: such a kind takes the dose whose share is closest to the target and is flagged off target. `calibrate --from FILE`
applies the amended rule to the per-run evidence of an earlier calibration file (same setting, horizon and replicates) without running
it again; the doses are those of a fresh run, because the runs are deterministic.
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

DEV_SEEDS = range(700001, 702000)             # development seeds (700001-701999: 701000 and up were added with revision R5); a registered run uses none of these
WORKERS = 4
FORMAT = 4                                    # 3: the forks of a run can carry doses (meta["fork"] = [h, replicates, doses])
#                                               4: a row carries the entropy account of its run and the circulation of its substrate


def burn_in_for(T):
    """The ticks left out before an account is read: `flow1_measures.BURN_IN`, or half of the run when the run is shorter than twice that
    (the tiny runs of the tests)."""
    return min(fx.BURN_IN, T // 2)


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
    doses = fork[2] if (fork and len(fork) > 2) else None                      # the strengths of the forks; None: the default battery
    for arm in arms:
        fork_at = (p.T - fork[0]) if (fork and arm != "P") else None            # the permutation arm is a diagnostic: no forks
        r = fm.run_arm(sub, arm, fork_at=fork_at, m=(fork[1] if fork else 4), doses=doses)
        row = fx.run_measures(r, sub, window=window)
        row["setting"] = name
        row["n_unmoved"] = sub.n_unmoved
        row["account_from"] = burn_in_for(p.T)
        if not p.recycle:                                                          # `through` is the loops' dissipation only without recycling
            row["account"] = fx.run_account(r, sub, row["account_from"])
        row["circulation"] = fx.circulation(r.substrate, row["account_from"])      # the substrate this run had (the shared one at lam = 0)
        if arm == "R" and p.T > 1000:                                              # the series the G5 gate is applied to
            alive_throughout = bool((r.series["n_alive"][-1000:] > 0).all())
            ser = fx.first_difference_series(r.series["total_store"]) if alive_throughout else None
            row["g5_series"] = None if ser is None else ser.tolist()
        rows.append(row)
    return rows


def sweep(settings, seeds, window, out, workers=WORKERS, fork=None, arms=fm.ARMS, extra_meta=None):
    tasks = [(name, params, s, window, fork, tuple(arms)) for name, params in settings.items() for s in seeds]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for part in ex.map(evaluate, tasks, chunksize=1):
            rows.extend(part)
    meta = {"settings": settings, "seeds": [seeds[0], seeds[-1], len(seeds)], "window": window, "seconds": round(time.time() - t0, 1),
            "dev_only": True, "numpy": np.__version__, "format": FORMAT, "fork": fork, "arms": list(arms)}
    meta.update(extra_meta or {})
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
    """(params, seed, arm): does that arm have a loop alive at the horizon? SR-1 asks it of R, SR-2 of N."""
    params, seed, arm = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    return bool(fm.run_arm(fm.make_substrate(p, seed), arm).series["n_alive"][-1] > 0)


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
                alive = list(ex.map(_alive_task, [(params, s, "R") for s in a_seeds], chunksize=2))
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


# ---------------------------------------------------------------------------------------------------------------------------
# the pre-declared rules SR-2 (the setting for P1) and SR-3 (the strengths of the viability battery): see the module docstring
# ---------------------------------------------------------------------------------------------------------------------------

SR2 = {
    "version": "SR-2",
    "arm": "N",                                                   # the heat arm alone: no R or S run enters the choice
    "ambient_grid": tuple(range(16, 41, 2)),                      # SR-1's grid ended at 16, where N was extinct in every selection seed
    "alive_range": (0.30, 0.70), "alive_target": 0.50,
    "seeds": (700001, 60),                                        # selection seeds (first seed, how many): those of SR-1's supply step
    "arms": ("R", "N", "S"),                                      # run at this setting; no P: R minus P is read at the SR-1 setting
}

SR3 = {
    "version": "SR-3",
    "kinds": ("cull", "starve", "thin"),                          # calibrated; shift stays at fm.DEFAULT_DOSE["shift"], the largest displacement
    "grid": (0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 0.98, 0.99),
    "target": 0.50, "range": (0.25, 0.75),                        # the replicates come from the frozen file (fork_reps per run, horizon fork_h)
    "reference": {"SR-1": {"arms": ("R", "S"), "seeds": (700001, 60)},      # the setting for P2, R minus P and the viability profile
                  "SR-2": {"arms": ("N",), "seeds": (700001, 100)}},        # the setting for P1, tau_v and the class mix
    # Amendment A1, made after SR-3 as first declared stopped at the SR-1 setting (no dose of "starve" has a pooled share in the range:
    # stores cut to nothing leave about four replicates in five alive) and before any check seed was run there. A kind with no dose in the
    # range no longer stops the calibration: it takes the dose of the grid whose pooled share is closest to the target (for a disturbance
    # that never gets half the replicates to fail, its strongest dose in effect) and is flagged as off target in the file and in the
    # reports. Where a dose is in the range nothing changes, because the range is symmetric about the target.
    "amendment": "A1",
}


def selection_seeds():
    """Every seed that any selection or calibration step used or will use: no check seed may be one of them."""
    ranges = [SR1["substrate_seeds"], SR1["supply_seeds"], SR2["seeds"]] + [v["seeds"] for v in SR3["reference"].values()]
    return set().union(*(set(range(first, first + n)) for first, n in ranges))


def choose_ambient(shares, rule=SR2):
    """SR-2. shares: {str(ambient): share of the selection seeds in which arm N has a loop alive at the horizon}. Among the ambient values
    of the grid whose share lies in the range (both ends count) the one closest to the target. A tie in exact arithmetic (0.45 and 0.55
    are both 0.05 from 0.5) is decided by the lower ambient, so the distances are compared rounded to 9 places, as in choose_supply.
    None when no value of the grid has a share in the range."""
    best = None
    for amb in rule["ambient_grid"]:
        if str(amb) not in shares:
            continue
        share = round(float(shares[str(amb)]), 9)
        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:
            key = (round(abs(share - rule["alive_target"]), 9), amb)
            if best is None or key < best:
                best = key
    return None if best is None else best[1]


def choose_dose(shares, rule=SR3):
    """SR-3, for one kind. shares: {repr(dose): pooled share of replicates with a loop alive at the horizon}. The dose of the grid whose
    share is closest to the target, provided that share lies in the range (both ends count); a tie (distances compared rounded to 9
    places) goes to the lower dose. None when no dose of the grid has a share in the range."""
    best = None
    for d in rule["grid"]:
        if repr(d) not in shares:
            continue
        share = round(float(shares[repr(d)]), 9)
        if rule["range"][0] <= share <= rule["range"][1]:
            key = (round(abs(share - rule["target"]), 9), d)
            if best is None or key < best:
                best = key
    return None if best is None else best[1]


def choose_dose_nearest(shares, rule=SR3):
    """SR-3 as amended (A1), for one kind. shares: {repr(dose): pooled share}. Returns (dose, on_target): the dose of the grid whose share is
    closest to the target (a tie, with the distances compared rounded to 9 places, goes to the lower dose) and whether that share lies in
    the range (both ends count). Where choose_dose finds a dose this is the same dose, because the range is symmetric about the target (a
    share outside it is farther from the target than any inside it); where choose_dose finds none this is the nearest and on_target is
    False. (None, False) when no dose of the grid has a share (no replicate was pooled)."""
    best = None
    for d in rule["grid"]:
        if repr(d) not in shares or not np.isfinite(float(shares[repr(d)])):
            continue
        share = round(float(shares[repr(d)]), 9)
        key = (round(abs(share - rule["target"]), 9), d)
        if best is None or key < best[0]:
            best = (key, share)
    if best is None:
        return None, False
    return best[0][1], bool(rule["range"][0] <= best[1] <= rule["range"][1])


def pool_runs(runs, kinds=SR3["kinds"], arms=None):
    """From a calibration's per-run table (a list of {"arm", "seed", "alive_t0", and, when a loop was alive at the fork tick, "none":
    [bool per replicate] and, per kind, {repr(dose): [bool per replicate]}}), the share of replicates with a loop alive at the horizon,
    pooled over the runs that had a loop alive at the fork tick (of the arms given, or of all): {"runs", "none", "shares": {kind:
    {repr(dose): share}}}. A replicate counts once however many runs there are: it is the replicate that is pooled, not the run."""
    use = [r for r in runs if r["alive_t0"] and (arms is None or r["arm"] in arms)]

    def share(lists):
        flat = [x for lst in lists for x in lst]
        return (sum(flat) / len(flat)) if flat else float("nan")

    out = {"runs": len(use), "none": share([r["none"] for r in use]), "shares": {}}
    for kind in kinds:
        doses = sorted({d for r in use for d in r[kind]}, key=float)
        out["shares"][kind] = {d: share([r[kind][d] for r in use]) for d in doses}
    return out


def off_target_kinds(runs, ref_arms, chosen, rule=SR3):
    """The kinds whose pooled share at their chosen dose lies outside the range of the rule, from the per-run evidence of a calibration."""
    shares = pool_runs(runs, rule["kinds"], ref_arms)["shares"]
    return [k for k in rule["kinds"] if not rule["range"][0] <= round(float(shares[k][repr(chosen[k])]), 9) <= rule["range"][1]]


def check_frozen(rec, sr2=SR2):
    """Refuse (SystemExit) a frozen-setting file that is not what its rule gives from the evidence stored with it. SR-1: geo, cascade and
    supply from the stored evidence. SR-2 (under the rule `sr2`): the ambient from the stored shares, and every other parameter as in
    the SR-1 setting that the file carries."""
    if rec.get("rule") == "SR-2":
        again = {"ambient": choose_ambient(rec["evidence"]["alive_share"], sr2)}
        if again["ambient"] is None or again != rec["chosen"] or rec["params"] != dict(rec["sr1_params"], ambient=again["ambient"]):
            raise SystemExit("refusing: the frozen setting %r is not what SR-2 gives from the evidence stored with it (%r)" % (rec["chosen"], again))
        return
    again = {"geo": choose_geo(rec["evidence"]["geo"]), "cascade": choose_cascade(rec["evidence"]["cascade"])}
    again["n_in"], again["ambient"] = choose_supply(rec["evidence"]["supply"]) or (None, None)
    if again != rec["chosen"] or any(rec["params"][k] != rec["chosen"][k] for k in again):
        raise SystemExit("refusing: the frozen setting %r is not what SR-1 gives from the evidence stored with it (%r)" % (rec["chosen"], again))


def check_calibration(cal, params, h, reps, rule=SR3):
    """The doses a calibration file gives, as {kind: dose} for all four kinds of the battery. Refuses (SystemExit) a file made by another
    rule, at another setting, at another horizon or with another number of replicates than the run it is for, from seeds other than
    the ones declared for its reference, or whose chosen doses are not what SR-3 gives from the per-run evidence stored with it."""
    if cal.get("rule") != rule["version"]:
        raise SystemExit("refusing: %r is not a calibration by %s" % (cal.get("rule"), rule["version"]))
    if cal["params"] != params or cal["h"] != h or cal["reps"] != reps:
        raise SystemExit("refusing: the calibration was made at another setting, horizon or number of replicates than the run it is for")
    ref = rule["reference"][cal["setting_rule"]]
    first, n = ref["seeds"]
    if sorted({r["seed"] for r in cal["runs"]}) != list(range(first, first + n)) or {r["arm"] for r in cal["runs"]} != set(ref["arms"]):
        raise SystemExit("refusing: the calibration's runs are not the reference runs SR-3 declares for the %s setting" % cal["setting_rule"])
    shares = pool_runs(cal["runs"], rule["kinds"], ref["arms"])["shares"]
    again = {kind: choose_dose_nearest(shares[kind], rule)[0] for kind in rule["kinds"]}
    if any(d is None for d in again.values()) or cal["chosen"] != dict(again, shift=fm.DEFAULT_DOSE["shift"]):
        raise SystemExit("refusing: the doses %r are not what SR-3 gives from the evidence stored with them (%r)" % (cal["chosen"], again))
    return dict(again, shift=fm.DEFAULT_DOSE["shift"])


def select_p1(frozen_path, out=None, workers=WORKERS, rule=SR2):
    """SR-2: from the setting SR-1 froze, the ambient at which the heat arm alone is alive at the horizon in about half of the
    selection seeds. The file is written (with the evidence) even when the rule finds nothing, and the selection then stops."""
    t0 = time.time()
    base = json.load(open(frozen_path))
    if base.get("rule") != "SR-1":
        raise SystemExit("refusing: SR-2 starts from the setting SR-1 froze, and this is a %r file" % (base.get("rule"),))
    check_frozen(base)
    seeds = seed_list(rule["seeds"][1], rule["seeds"][0])
    shares = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for amb in rule["ambient_grid"]:
            alive = list(ex.map(_alive_task, [(dict(base["params"], ambient=amb), s, rule["arm"]) for s in seeds], chunksize=2))
            shares[str(amb)] = float(np.mean(alive))
    ambient = choose_ambient(shares, rule)
    record = {"rule": rule["version"], "dev_only": True, "sr1_params": base["params"], "sr1_chosen": base["chosen"],
              "params": None if ambient is None else dict(base["params"], ambient=ambient),
              "chosen": None if ambient is None else {"ambient": ambient}, "arms": list(rule["arms"]),
              "evidence": {"alive_share": shares}, "check_seeds": base["check_seeds"], "fork_h": base["fork_h"],
              "fork_reps": base["fork_reps"], "window": base["window"], "rule_text": {k: v for k, v in rule.items()},
              "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump(record, f, indent=1)
    if ambient is None:
        raise SystemExit("SR-2: no ambient in %r has the heat arm alive in %r of the selection seeds (shares %r); stopping, the grid is "
                         "not widened here" % (rule["ambient_grid"], rule["alive_range"], shares))
    return record


def _calibration_task(task):
    """(params, seed, arm, kinds, grid, h, m): the arm run to the fork tick; if a loop is alive there, m undisturbed forks and, for each
    kind, m forks at every dose of the grid, each to the horizon. The run itself is not carried on to the horizon."""
    params, seed, arm, kinds, grid, h, m = task
    if seed not in DEV_SEEDS:
        raise SystemExit("refusing seed %r: outside the development range" % seed)
    p = fm.Params(**params)
    w = fm.World(fm.make_substrate(p, seed), arm)
    while w.t < p.T - h:
        w.step()
    row = {"arm": arm, "seed": seed, "alive_t0": bool(w.occ.any()), "n_alive_t0": int(w.occ.sum())}
    if row["alive_t0"]:
        row["none"] = fm.run_forks(w, ("none",), m)["none"]
        for kind in kinds:
            row[kind] = {repr(d): v for d, v in fm.run_dose_response(w, kind, grid, m).items()}
    return row


def calibrate(frozen_path, out=None, workers=WORKERS, rule=SR3, from_path=None):
    """SR-3, with amendment A1: the doses of cull, starve and thin at which half of the replicates fail, at the setting of a frozen file,
    from the reference runs the rule declares for that setting. A kind with no dose whose pooled share is in the range takes the dose
    closest to the target and is flagged off target (first declared, the calibration stopped there). `from_path`: a calibration file at the
    same setting, horizon and number of replicates, whose per-run evidence is used instead of running the reference runs again."""
    t0 = time.time()
    base = json.load(open(frozen_path))
    check_frozen(base)
    ref = rule["reference"][base["rule"]]
    h, m = base["fork_h"], base["fork_reps"]
    if from_path:
        old = json.load(open(from_path))
        if (old.get("rule") != rule["version"] or old.get("setting_rule") != base["rule"] or old.get("params") != base["params"]
                or old.get("h") != h or old.get("reps") != m):
            raise SystemExit("refusing: %s is not a calibration by %s at the setting, horizon and number of replicates of %s" % (
                from_path, rule["version"], frozen_path))
        runs, spent = old["runs"], old["seconds"]
    else:
        seeds = seed_list(ref["seeds"][1], ref["seeds"][0])
        tasks = [(base["params"], s, arm, rule["kinds"], rule["grid"], h, m) for s in seeds for arm in ref["arms"]]
        with ProcessPoolExecutor(max_workers=workers) as ex:
            runs = list(ex.map(_calibration_task, tasks, chunksize=1))
        spent = None
    pooled = pool_runs(runs, rule["kinds"], ref["arms"])
    doses = {kind: choose_dose_nearest(pooled["shares"][kind], rule)[0] for kind in rule["kinds"]}
    empty = [k for k, d in doses.items() if d is None]
    chosen = None if empty else dict(doses, shift=fm.DEFAULT_DOSE["shift"])
    achieved = {k: pooled["shares"][k][repr(d)] for k, d in doses.items() if d is not None}
    by_arm = {arm: {k: pool_runs(runs, rule["kinds"], (arm,))["shares"][k][repr(d)] for k, d in doses.items() if d is not None}
              for arm in ref["arms"] if any(r["alive_t0"] and r["arm"] == arm for r in runs)}
    record = {"rule": rule["version"], "amendment": rule.get("amendment"), "dev_only": True, "setting_rule": base["rule"], "params": base["params"],
              "reference_arms": list(ref["arms"]), "seeds": list(ref["seeds"]), "h": h, "reps": m, "kinds": list(rule["kinds"]),
              "grid": list(rule["grid"]), "runs": runs, "runs_from": os.path.basename(from_path) if from_path else None,
              "pooled": {"runs_alive_at_fork_tick": pooled["runs"], "none": pooled["none"], "shares": pooled["shares"]},
              "chosen": chosen, "off_target": [] if empty else off_target_kinds(runs, ref["arms"], chosen, rule),
              "achieved": achieved, "achieved_by_arm": by_arm,
              "rule_text": {k: v for k, v in rule.items()}, "seconds": spent if from_path else round(time.time() - t0, 1), "numpy": np.__version__}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump(record, f)
    if empty:
        raise SystemExit("SR-3: no replicate was pooled for %s (no reference run had a loop alive at the fork tick); nothing to calibrate" % ", ".join(empty))
    if from_path:
        check_calibration(record, base["params"], h, m, rule)                                         # its runs must be the reference runs the rule declares
    return record


def primary(frozen_path, out=None, workers=WORKERS, seeds=None, start=None, calibration_path=None, arms=None):
    """A primary run at the setting of a frozen file (SR-1: the setting for P2 and R minus P, all four arms; SR-2: the setting for P1,
    R, N and S) on check seeds, with the forks at the doses of a calibration file if one is given (else the default battery)."""
    rec = json.load(open(frozen_path))
    check_frozen(rec)
    n = seeds or rec["check_seeds"][1]
    first = start or rec["check_seeds"][0]
    chosen = seed_list(n, first)
    if selection_seeds() & set(chosen):
        raise SystemExit("refusing: the check seeds overlap the selection seeds (%d of them)" % len(selection_seeds() & set(chosen)))
    cal = doses = None
    if calibration_path:
        cal = json.load(open(calibration_path))
        doses = check_calibration(cal, rec["params"], rec["fork_h"], rec["fork_reps"])
    which = tuple(arms or rec.get("arms") or fm.ALL_ARMS)
    extra = {"setting_rule": rec["rule"], "calibration": None if cal is None else {
        "rule": cal["rule"], "chosen": cal["chosen"],
        "off_target": off_target_kinds(cal["runs"], SR3["reference"][cal["setting_rule"]]["arms"], cal["chosen"])}}
    return sweep({"frozen": rec["params"]}, chosen, rec["window"], out, workers, fork=(rec["fork_h"], rec["fork_reps"], doses), arms=which,
                 extra_meta=extra)


# ---------------------------------------------------------------------------------------------------------------------------
# the report on a primary run
# ---------------------------------------------------------------------------------------------------------------------------

def _doses_text(fork):
    doses = fork[2] if len(fork) > 2 else None
    if not doses:
        return "the fixed battery of the second version (cull, starve and thin at one half, shift at half the lattice)"
    return "calibrated (SR-3): " + ", ".join("%s %g" % (k, doses[k]) for k in fm.BATTERY)


def _lifetimes(data, arm, seeds, T):
    by = {r["seed"]: r for r in data["rows"] if r["arm"] == arm}
    return np.array([lifetime_of(by[s], T) for s in seeds], float)


ACCOUNT_COLUMNS = ("sigma", "stock", "omega", "tau", "through", "loop_share", "capture")      # the keys of flow1_measures.entropy_account
CIRCULATION_COLUMNS = ("freed", "stock", "omega_bound", "tau_bound", "mean_level", "overflow_share")   # the keys of flow1_measures.circulation
ACCOUNT_CONTRASTS = (("R", "S"), ("R", "P"))      # the pairs with the same supply, which differ only in where the release lands; R minus N has more supply
ACCOUNT_READ = ("omega", "loop_share", "capture")  # what is contrasted


def _account_block(by, seeds, T):
    """The entropy account of the arms of a primary run, for `primary_report`: the mean of each arm over every seed, the circulation of the
    substrate, and the paired contrasts of R with S (and with P where the run has it) on the speed of circulation, the share of the
    dissipation that passed through loops and the capture, over the seeds in which both arms have a loop alive at T (the loop share and the
    capture are zero in a run with no loop in the window, so the other seeds would put the survival contrast into these too). A file of
    format 3 or earlier, or a run with recycling on, has no account: the block says so. Descriptive: development seeds."""
    arms = [a for a in by if all("account" in by[a][s] for s in seeds)]
    if not arms:
        print("\nentropy account: not recorded in this file (written before format 4, or run with the loops' recycling on); `primary` run again, to a new "
              "file, records it, and the numbers above do not change")
        return None
    start = by[arms[0]][seeds[0]].get("account_from", 0)
    print("\nentropy account (per tick over ticks %d..%d: the ledger read as the production and the circulation of entropy)" % (start, T - 1))
    print("  arm   runs     sigma     stock     omega       tau   through  loop share  capture      (means over every seed)")
    means = {}
    for a in arms:
        m = {k: float(np.mean([by[a][s]["account"][k] for s in seeds])) for k in ACCOUNT_COLUMNS}
        means[a] = m
        print("  %s   %5d  %8.3f  %8.2f  %8.5f  %8.3f  %8.3f  %10.4f  %7.4f" % (
            a, len(seeds), m["sigma"], m["stock"], m["omega"], m["tau"], m["through"], m["loop_share"], m["capture"]))
    circ = None
    if all("circulation" in by[arms[0]][s] for s in seeds):
        circ = {k: float(np.mean([by[arms[0]][s]["circulation"][k] for s in seeds])) for k in CIRCULATION_COLUMNS}
        print("  the bound account of the substrate (no loop, no arm; the same in every arm): %.2f quanta freed per tick from a stock of %.1f, "
              "omega_bound %.5f, tau_bound %.2f ticks; mean form level %.3f; %.2f%% of the influx lost at the ceiling" % (
                  circ["freed"], circ["stock"], circ["omega_bound"], circ["tau_bound"], circ["mean_level"], 100 * circ["overflow_share"]))
    contrasts = {}
    for a, b in ACCOUNT_CONTRASTS:
        if a not in arms or b not in arms:
            continue
        both = [s for s in seeds if by[a][s]["alive"] and by[b][s]["alive"]]
        for key in ACCOUNT_READ:
            d = [by[a][s]["account"][key] - by[b][s]["account"][key] for s in both]
            if len([x for x in d if np.isfinite(x)]) < 2:
                print("  %s minus %s, %-10s over %3d seeds with a loop alive at T in both: too few to test" % (a, b, key, len(both)))
                continue
            t = fx.signflip_test(d, "two-sided")
            contrasts[(a, b, key)] = t
            print("  %s minus %s, %-10s over %3d seeds with a loop alive at T in both: mean %+.5f (SE %.5f)  higher in %d, lower in %d   p = %.4g" % (
                a, b, key, t["n"], t["mean"], t["se"], t["positive"], t["negative"], t["p"]))
    print("    (sigma, what is dissipated per tick, is fixed by the influx, so it differs between arms only by the change of the stock over the window:")
    print("     the arms differ in how much stays undissipated (stock, so omega = sigma / stock and tau = 1 / omega) and in how much of the dissipation")
    print("     passes through loops. P is a permutation of this run's own event sites. Two-sided sign-flip p, no correction for the number of contrasts;")
    print("     descriptive, on development seeds. R minus N is not shown: R has more supply.)")
    return {"from": start, "means": means, "circulation": circ, "contrasts": contrasts}


def primary_report(path, tau_q=0.90, min_null=20):
    data = load(path)
    rows = data["rows"]
    by = {a: {r["seed"]: r for r in rows if r["arm"] == a} for a in arms_in(rows)}
    T = data["meta"]["settings"]["frozen"]["T"]
    seeds = sorted(set.intersection(*(set(v) for v in by.values())))
    fork = data["meta"]["fork"]
    role = {"SR-1": "the SR-1 setting (P2 and R minus P are read here)", "SR-2": "the SR-2 setting (P1, tau_v and the class mix are read here)"}.get(
        data["meta"].get("setting_rule"), "a setting of the second version")
    print("DEVELOPMENT ONLY. %d check seeds %s, T=%d, forks at %d (h=%s, %s replicates); nothing here is registered" % (
        len(seeds), data["meta"]["seeds"][:2], T, T - fork[0], fork[0], fork[1]))
    print("setting:", json.dumps({k: v for k, v in data["meta"]["settings"]["frozen"].items() if k in ("geo", "cascade", "n_in", "ambient")}),
          " - ", role)
    print("strengths of the viability battery:", _doses_text(fork))
    off = (data["meta"].get("calibration") or {}).get("off_target")
    if off:
        print("  off target (the pooled share of replicates alive at T at that dose, in the calibration, lies outside %r; the dose is the nearest the "
              "grid has to a half): %s" % (SR3["range"], ", ".join(off)))
    print("\nlifetime (ticks, censored at T), loops alive at T")
    for a, v in by.items():
        lt = np.array([lifetime_of(v[s], T) for s in seeds])
        print("  %s  mean lifetime %7.1f  alive at T %3d of %d" % (a, lt.mean(), sum(v[s]["alive"] for s in seeds), len(seeds)))
    life = {a: _lifetimes(data, a, seeds, T) for a in by}
    p1 = fx.signflip_test(life["R"] - life["N"], "greater") if "N" in life else None
    p2 = fx.signflip_test(life["R"] - life["S"], "two-sided") if "S" in life else None
    p3 = fx.signflip_test(life["R"] - life["P"], "two-sided") if "P" in life else None
    print()
    for label, text, t in (("P1", "R minus N on lifetime, one-sided ", p1), ("P2", "R minus S on lifetime, two-sided ", p2),
                           ("P3", "R minus P on lifetime, two-sided ", p3)):
        if t is not None:
            print("%s  %s: mean %+8.1f (SE %.1f)  R longer in %d, shorter in %d of %d   p = %.4g" % (
                label, text, t["mean"], t["se"], t["positive"], t["negative"], t["n"], t["p"]))
    print("    (the three are one family, Holm-adjusted over the two files of the two settings: see `family`; P is a permutation of this run's own")
    print("     event sites, so R minus P asks whether the pairing of release with breakdown matters when the place is the same)")
    print("    (descriptive: the selection used other seeds, but these are still development seeds)")
    # ---- the entropy account
    account = _account_block(by, seeds, T)
    # ---- viability
    print("\nviability index, runs with a loop alive at the fork tick")
    vi = {}
    for a in ("R", "N", "S"):
        if a not in by:
            continue
        rs = [by[a][s] for s in seeds if "vi" in by[a][s]]
        vi[a] = rs
        if not rs:
            print("  %s  none alive at the fork tick" % a)
            continue
        prof = {k: np.mean([r["vi_profile"][k] for r in rs]) for k in fm.PERTURBATIONS}
        print("  %s  n=%3d  VI mean %.3f  base %.3f  breadth mean %.2f   profile %s" % (
            a, len(rs), np.mean([r["vi"] for r in rs]), np.mean([r["vi_base"] for r in rs]), np.mean([r["vi_breadth"] for r in rs]),
            " ".join("%s %.2f" % (k, prof[k]) for k in fm.PERTURBATIONS)))
    both = [s for s in seeds if "S" in by and "vi" in by["R"][s] and "vi" in by["S"][s]]
    if len(both) >= 2:
        for label, key in (("VI", None), ("shift (place)", "shift"), ("thin (quantity)", "thin"), ("cull", "cull"), ("starve", "starve")):
            d = [by["R"][s]["vi"] - by["S"][s]["vi"] if key is None else by["R"][s]["vi_profile"][key] - by["S"][s]["vi_profile"][key] for s in both]
            t = fx.signflip_test(d, "two-sided")
            print("  R minus S, %-16s over %3d seeds with both alive at the fork tick: mean %+.3f (SE %.3f)  p = %.4g" % (
                label, len(both), t["mean"], t["se"], t["p"]))
        n_loops = {a: float(np.median([by[a][s]["n_alive_t0"] for s in both])) for a in ("R", "S")}
        print("  (R and S have the same supply but not the same number of loops at the fork tick: the median over these seeds is %g in R and %g in S, so "
              "these contrasts are not size-matched; `dev/extras/size_match_vi.py` looks at that. R minus N is not shown as a viability contrast: "
              "R has more supply.)" % (n_loops["R"], n_loops["S"]))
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
            if a not in vi:
                continue
            cls = [fx.classify_v(r["alive"], r["vi"], tau) for r in vi.get(a, [])]
            print("  %s  creative %3d  captured %3d  (of %d with a loop alive at the fork tick, and %d alive at T)" % (
                a, cls.count("creative"), cls.count("captured"), len(cls), sum(r["alive"] for r in vi.get(a, []))))
        print("  (R and S have more flow than N, so their class mix against N's threshold mixes supply with origin: R against S is the comparison")
        print("   that does not.)")
    # ---- G5
    g = g5_from_rows(rows)
    print("\nG5 gate (first differences of the total store, window 1000, lag 3, q=%.1f; at least %d of %d planted, at most %d of %d noise)" % (
        fx.G5_PLANTED, fx.G5_X, fx.G5_N, fx.G5_Y, fx.G5_N))
    if g["evaluated"]:
        print("  planted flagged %d of %d, noise flagged %d of %d -> %s" % (g["planted"], g["n"], g["noise"], g["n"], "PASS" if g["passed"] else "FAIL"))
    else:
        print("  not evaluated: %d usable R series (a loop alive throughout the window, differences not constant), %d are needed" % (g["n_usable"], g["n"]))
    return {"p1": p1, "p2": p2, "p3": p3, "g5": g, "account": account}


def family_report(p1_path, p2_path):
    """The three primary contrasts as one family, Holm-adjusted: P1 (R minus N on lifetime, one-sided) from the SR-2 setting's run and P2
    (R minus S, two-sided) and P3 (R minus P, two-sided) from the SR-1 setting's run. Descriptive on development seeds."""
    d1, d2 = load(p1_path), load(p2_path)
    if d1["meta"].get("setting_rule") != "SR-2" or d2["meta"].get("setting_rule") != "SR-1":
        raise SystemExit("refusing: the first file must be the primary run at the SR-2 setting (P1) and the second the one at the SR-1 setting "
                         "(P2 and R minus P)")
    out = []
    for label, text, data, other, alt in (("P1", "R minus N, one-sided", d1, "N", "greater"), ("P2", "R minus S, two-sided", d2, "S", "two-sided"),
                                          ("P3", "R minus P, two-sided", d2, "P", "two-sided")):
        T = data["meta"]["settings"]["frozen"]["T"]
        arms = {a: {r["seed"] for r in data["rows"] if r["arm"] == a} for a in ("R", other)}
        if not arms["R"] or not arms[other]:
            raise SystemExit("refusing: %s needs arms R and %s in %s" % (label, other, "its file"))
        seeds = sorted(arms["R"] & arms[other])
        t = fx.signflip_test(_lifetimes(data, "R", seeds, T) - _lifetimes(data, other, seeds, T), alt)
        out.append((label, text, data["meta"]["settings"]["frozen"]["ambient"], t))
    adjusted = fx.holm_adjust([t["p"] for *_, t in out])
    print("DEVELOPMENT ONLY. The three primary contrasts on lifetime, Holm-adjusted over the family of three; nothing here is registered")
    for (label, text, amb, t), adj in zip(out, adjusted):
        print("  %s  %-22s ambient %2d  mean %+8.1f (SE %.1f)  R longer in %3d, shorter in %3d of %3d   p = %.4g   adjusted p = %.4g%s" % (
            label, text, amb, t["mean"], t["se"], t["positive"], t["negative"], t["n"], t["p"], adj,
            "" if t["exact"] else "   (200,000 random sign patterns; the smallest p it can give is 1/200001)"))
    print("  (P1 is read at the SR-2 setting, P2 and P3 at the SR-1 setting, so the family spans two settings. On development seeds all of")
    print("   this is descriptive.)")
    return {"tests": [t for *_, t in out], "p": [t["p"] for *_, t in out], "adjusted": adjusted}


def calibration_report(path):
    """The pooled dose-response curves of a calibration file, the doses it chose and the share reached at them (in all and by arm)."""
    cal = json.load(open(path))
    pooled = pool_runs(cal["runs"], cal["kinds"], cal["reference_arms"])
    print("DEVELOPMENT ONLY. SR-3 at the %s setting: reference arms %s, seeds %s, forks at T - %d, %d replicates; %d of %d reference runs "
          "had a loop alive at the fork tick" % (cal["setting_rule"], "+".join(cal["reference_arms"]), cal["seeds"][:2], cal["h"], cal["reps"],
                                                  pooled["runs"], len(cal["runs"])))
    print("share of replicates with a loop alive at the horizon, undisturbed: %.3f" % pooled["none"])
    for kind in cal["kinds"]:
        row = pooled["shares"][kind]
        print("  %-6s  %s" % (kind, "  ".join("%g:%.2f" % (float(d), row[d]) for d in sorted(row, key=float))))
    if cal["chosen"] is None:
        print("no dose chosen in this file: SR-3 as first declared stopped because a kind had no dose of the grid with a pooled share in %r "
              "(`calibrate --from` makes the amended record from these runs)" % (SR3["range"],))
        return cal
    print("chosen (the pooled share nearest a half):  %s" % ", ".join("%s %g" % (k, cal["chosen"][k]) for k in fm.BATTERY))
    print("pooled share at the chosen doses:  %s" % ", ".join("%s %.3f" % (k, v) for k, v in cal["achieved"].items()))
    off = off_target_kinds(cal["runs"], cal["reference_arms"], cal["chosen"])
    if off:
        print("OFF TARGET (the share at the chosen dose lies outside %r, so no dose of the grid gets about half of the replicates to fail): %s" % (
            SR3["range"], ", ".join(off)))
    for arm, shares in cal["achieved_by_arm"].items():
        print("  %s alone at those doses:  %s" % (arm, ", ".join("%s %.3f" % (k, v) for k, v in shares.items())))
    return cal


def g5_from_rows(rows):
    series = [r.get("g5_series") for r in rows if r["arm"] == "R"]
    return fx.g5_gate([np.asarray(s) if s is not None else None for s in series])


def _free(path, overwrite):
    """The commands that write the evidence refuse to replace a file that is there, unless told to: the default --out of `primary` is
    the second version's committed dev/primary.json."""
    if path and os.path.exists(path) and not overwrite:
        raise SystemExit("refusing to overwrite %s (pass --overwrite to replace it)" % path)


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
    se.add_argument("--overwrite", action="store_true")
    s1 = sub.add_parser("select-p1")
    s1.add_argument("--frozen", default=os.path.join(HERE, "dev", "frozen_params.json"))
    s1.add_argument("--out", default=os.path.join(HERE, "dev", "frozen_p1.json"))
    s1.add_argument("--overwrite", action="store_true")
    ca = sub.add_parser("calibrate")
    ca.add_argument("frozen")
    ca.add_argument("--out", required=True)
    ca.add_argument("--overwrite", action="store_true")
    ca.add_argument("--from", dest="from_path", default=None,
                    help="use the per-run evidence of this earlier calibration file (same setting, horizon and replicates) instead of running it again")
    pr = sub.add_parser("primary")
    pr.add_argument("--overwrite", action="store_true")
    pr.add_argument("--frozen", default=os.path.join(HERE, "dev", "frozen_params.json"))
    pr.add_argument("--calibration", default=None)
    pr.add_argument("--arms", default=None, help="for instance RNS; by default the arms the frozen file names")
    pr.add_argument("--out", default=os.path.join(HERE, "dev", "primary.json"))
    pr.add_argument("--seeds", type=int, default=None)
    pr.add_argument("--start", type=int, default=None)
    pp = sub.add_parser("primary-report")
    pp.add_argument("path")
    fa = sub.add_parser("family")
    fa.add_argument("p1_file")
    fa.add_argument("p2_file")
    cr = sub.add_parser("calibration-report")
    cr.add_argument("path")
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
        _free(a.out, a.overwrite)
        rec = select(a.out)
        print("DEVELOPMENT ONLY. SR-1 chose", json.dumps(rec["chosen"]), "in %.0fs" % rec["seconds"])
        print(json.dumps(rec["evidence"], indent=1))
    elif a.cmd == "select-p1":
        _free(a.out, a.overwrite)
        rec = select_p1(a.frozen, a.out)
        print("DEVELOPMENT ONLY. SR-2 chose", json.dumps(rec["chosen"]), "in %.0fs" % rec["seconds"])
        print(json.dumps(rec["evidence"], indent=1))
    elif a.cmd == "calibrate":
        _free(a.out, a.overwrite)
        rec = calibrate(a.frozen, a.out, from_path=a.from_path)
        print("DEVELOPMENT ONLY. SR-3 chose", json.dumps(rec["chosen"]), "in %.0fs; pooled share at those doses %s" % (
            rec["seconds"], json.dumps({k: round(v, 3) for k, v in rec["achieved"].items()})))
        if rec["off_target"]:
            print("OFF TARGET:", ", ".join(rec["off_target"]), "(the pooled share at the chosen dose lies outside %r)" % (SR3["range"],))
    elif a.cmd == "primary":
        _free(a.out, a.overwrite)
        meta, rows = primary(a.frozen, a.out, seeds=a.seeds, start=a.start, calibration_path=a.calibration, arms=tuple(a.arms) if a.arms else None)
        print("DEVELOPMENT ONLY: %d seeds x %d arms in %.0fs -> %s" % (meta["seeds"][2], len(meta["arms"]), meta["seconds"], a.out))
    elif a.cmd == "family":
        family_report(a.p1_file, a.p2_file)
    elif a.cmd == "calibration-report":
        calibration_report(a.path)
    elif a.cmd == "primary-report":
        primary_report(a.path)
    elif a.cmd == "g5gate":
        print(json.dumps(g5_from_rows(load(a.path)["rows"])))
    else:
        show(a.path)


if __name__ == "__main__":
    main()
