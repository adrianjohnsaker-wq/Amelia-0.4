"""FLOW-1 stage 0, exploration part C of the next stage: is mobility a trade-off?   DEVELOPMENT ONLY.

The setting, the rule and the order of the configurations were written into the design note ("The next stage", under "Amendments of
7 December 2026") before this was built or run. Nothing here is registered or sealed, and the numbers are descriptive.

The SR-1 setting of dev/frozen_params.json, arm R, births and links on, traits on and mobility on, kind copy (a population stays at the value
it starts with), first loops with early 0.5 and linking 0.5 and, all of them, a moving of 0, 0.25, 0.5, 0.75 or 1, and a mixture (half of the
first loops at 0 and half at 1, in the order of their cells). T = 6,000; at tick 5,000 every world with a loop alive is forked 4 times at each
of none, cull, starve, thin and shift at the calibrated strengths (cull 0.95, starve 0.98, thin 0.20, shift 1.0). Development seeds
700201-700280. Per configuration `(move_below, move_cost)` and per value: the share of forks alive at T per perturbation, the viability index
(the mean of the four shocks), births, links, lifetime, and the moves per loop-tick in the 500 ticks before the fork.

The precondition of the note: moving 1 against moving 0, paired by seed over the seeds with a loop alive at the fork tick in both, differs
in sign between two of cull, starve, thin and shift, each difference at least twice its standard error away from 0, and moving 1 makes at
least 0.005 moves per loop-tick. The configurations are tried in the order (10, 1), (16, 1), (10, 2), (16, 2), each only if the one before
did not meet the precondition; the first that meets it is frozen. The mixture is reported against the mean of the pure values at 0 and at 1
and has no part in the rule.

Run from the folder flow1:   python3 dev/extras/mobility_trade_off.py [--report-only] [--smoke] [--only=N]
(--smoke runs two seeds at T = 400 into scratch files, only to see that the code paths run; --only=N runs configuration N (0 to 3) alone and
does not look at the precondition; --report-only prints the report of the files that exist, and the verdict of the rule on them.)"""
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
SEEDS = list(range(700201, 700203 if SMOKE else 700281))
T_RUN = 400 if SMOKE else 6000
FORK_AT = 300 if SMOKE else 5000
WINDOW = 100 if SMOKE else 500                                # the moves per loop-tick are read over the WINDOW ticks before the fork
M = 2 if SMOKE else 4
PERT = fm.PERTURBATIONS
SHOCKS = fm.BATTERY
CAL = {"cull": 0.95, "starve": 0.98, "thin": 0.20, "shift": 1.0}
CONFIGS = ((10, 1), (16, 1), (10, 2), (16, 2))                # (move_below, move_cost), in the order they are tried
VALUES = (0.0, 0.25, 0.5, 0.75, 1.0, "mix")
MIN_FLIGHT = 0.005                                            # moves per loop-tick that moving 1 must make
MIN_SE = 2.0                                                  # the distance from 0 of a difference, in standard errors


def out_path(c):
    return os.path.join(ROOT, "dev", "mobility_trade_off_c%d%s.json" % (c, "_smoke" if SMOKE else ""))


def params(c):
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.cascade, p.n_in, p.ambient, p.b, p.birth, p.link_on) == (0.6, 0.10, 3, 12, 0.25, True, True)
    below, cost = CONFIGS[c]
    return p.with_(T=T_RUN, traits=True, mobile=True, birth_kind="copy", early_span=14, link_span=6.0, move_below=below, move_cost=cost, move_p=1.0)


def founders(p, value):
    row = np.array([0.0 if i % 2 == 0 else 1.0 for i in range(p.n0)]) if value == "mix" else np.full(p.n0, float(value))
    return np.vstack([np.full(p.n0, 0.5), np.full(p.n0, 0.5), row])


def evaluate(task):
    c, seed, value = task
    p = params(c)
    sub = fm.make_substrate(p, seed)
    w = fm.World(sub, "R", founders=founders(p, value))
    row = dict(config=c, seed=seed, value=value)
    while w.t < p.T:
        if w.t == FORK_AT:
            lo = FORK_AT - WINDOW
            loop_ticks = int(w.series["n_alive"][lo:FORK_AT].sum())
            row.update(n_at_fork=int(w.occ.sum()), alive_at_fork=bool(w.occ.any()), digest=sub.digest,
                       flights=float(w.moves[lo:FORK_AT].sum() / loop_ticks) if loop_ticks else float("nan"))
            if w.occ.any():
                cal = fm.run_forks(w, PERT, M, doses=CAL)
                row["cal"] = {k: float(np.mean(v)) for k, v in cal.items()}
                row["vi"] = fx.viability_index(cal)["vi"]
        w.step()
    s = w.series
    row.update(alive=bool(s["n_alive"][-1] > 0), lifetime=fx.lifetime(s["n_alive"]), births=int(s["births"].sum()), links=int(s["formed"].sum()),
               moves=int(w.moves.sum()))
    return row


def run_config(c, workers=4):
    t0 = time.time()
    tasks = [(c, seed, v) for seed in SEEDS for v in VALUES]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(evaluate, tasks, chunksize=1))
    assert all(len({r["digest"] for r in rows if r["seed"] == s and "digest" in r}) <= 1 for s in SEEDS), "the values of a seed must share one substrate"
    meta = {"dev_only": True, "smoke": SMOKE, "config": c, "move_below": CONFIGS[c][0], "move_cost": CONFIGS[c][1], "seeds": [SEEDS[0], SEEDS[-1], len(SEEDS)],
            "T": T_RUN, "fork_at": FORK_AT, "window": WINDOW, "m": M, "cal": CAL, "values": [str(v) for v in VALUES], "params": params(c).__dict__,
            "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    json.dump({"meta": meta, "rows": rows}, open(out_path(c), "w"))
    return meta


# ---------------------------------------------------------------------------------------------------------------------------
# the report and the rule
# ---------------------------------------------------------------------------------------------------------------------------

def paired(rows, a, b, key):
    """Seed-paired differences a minus b of key(row) over the seeds with a loop alive at the fork tick in both."""
    ra = {r["seed"]: r for r in rows if r["value"] == a and r["alive_at_fork"]}
    rb = {r["seed"]: r for r in rows if r["value"] == b and r["alive_at_fork"]}
    return np.array([key(ra[s]) - key(rb[s]) for s in sorted(set(ra) & set(rb))], float)


def contrast(d):
    d = d[np.isfinite(d)]
    if len(d) < 2:
        return dict(n=len(d), mean=float("nan"), se=float("nan"), p=1.0)
    t = fx.signflip_test(d, "two-sided")
    return dict(n=t["n"], mean=t["mean"], se=t["se"], p=t["p"])


def rule(rows):
    """The precondition of the note, applied to one configuration's rows. Returns (met, text lines, the pair for H2b.3)."""
    lines = []
    cs = {k: contrast(paired(rows, 1.0, 0.0, lambda r, k=k: r["cal"][k])) for k in SHOCKS}
    flights = [r["flights"] for r in rows if r["value"] == 1.0 and r["alive_at_fork"] and np.isfinite(r["flights"])]
    f1 = float(np.mean(flights)) if flights else float("nan")
    z = {k: (c["mean"] / c["se"] if c["se"] and np.isfinite(c["se"]) and c["se"] > 0 else 0.0) for k, c in cs.items()}
    for k in SHOCKS:
        lines.append("    %-7s moving 1 minus moving 0: n=%-3d %+.4f (SE %.4f)  %+.2f SE   two-sided p=%.3g" % (k, cs[k]["n"], cs[k]["mean"], cs[k]["se"], z[k], cs[k]["p"]))
    pos = [k for k in SHOCKS if z[k] >= MIN_SE]
    neg = [k for k in SHOCKS if z[k] <= -MIN_SE]
    active = np.isfinite(f1) and f1 >= MIN_FLIGHT
    met = bool(pos and neg and active)
    lines.append("    moves per loop-tick at moving 1: %.4f (needs %.3f): %s" % (f1, MIN_FLIGHT, "yes" if active else "NO"))
    lines.append("    moving 1 better by at least %.0f SE under: %s;  moving 0 better by at least %.0f SE under: %s" % (
        MIN_SE, ", ".join(pos) or "none", MIN_SE, ", ".join(neg) or "none"))
    pair = None
    if pos and neg:
        pair = (max(pos, key=lambda k: z[k]), min(neg, key=lambda k: z[k]))
        lines.append("    the pair for H2b.3: moving 1 best under %s, moving 0 best under %s" % pair)
    lines.append("    PRECONDITION %s" % ("MET" if met else "NOT MET"))
    return met, lines, pair


def report_config(c):
    path = out_path(c)
    data = json.load(open(path))
    meta, rows = data["meta"], data["rows"]
    print("\nCONFIGURATION %d: move_below %d, move_cost %d.  seeds %d-%d (%d), T = %d, forks at %d (m = %d), moves read over the %d ticks before the fork (%.0f s, numpy %s)" % (
        c, meta["move_below"], meta["move_cost"], meta["seeds"][0], meta["seeds"][1], meta["seeds"][2], meta["T"], meta["fork_at"], meta["m"], meta["window"],
        meta["seconds"], meta["numpy"]))
    print("  value   alive@fork n@fork moves/loop-tick | share of forks alive at T:  none   cull   starve thin   shift  | vi (SE)         | births  links  lifetime  runs alive@T")
    for v in VALUES:
        rs = [r for r in rows if str(r["value"]) == str(v)]
        af = [r for r in rs if r["alive_at_fork"]]
        cells = " ".join("%-6.3f" % np.mean([r["cal"][k] for r in af]) if af else "%-6s" % "-" for k in PERT)
        vis = [r["vi"] for r in af]
        fl = [r["flights"] for r in af if np.isfinite(r["flights"])]
        print("  %-7s %-10.2f %-7.1f %-16.4f | %s | %.3f (%.3f)  n=%-3d | %-7.1f %-6.1f %-9.0f %.2f" % (
            v, len(af) / len(rs), np.mean([r["n_at_fork"] for r in af]) if af else float("nan"), np.mean(fl) if fl else float("nan"), cells,
            np.mean(vis) if vis else float("nan"), (np.std(vis, ddof=1) / np.sqrt(len(vis))) if len(vis) > 1 else float("nan"), len(vis),
            np.mean([r["births"] for r in rs]), np.mean([r["links"] for r in rs]), np.mean([r["lifetime"] for r in rs]), np.mean([r["alive"] for r in rs])))
    print("  Every value against moving 0, on the viability index (paired by seed; descriptive):")
    for v in VALUES[1:]:
        t = contrast(paired(rows, v if v == "mix" else float(v), 0.0, lambda r: r["vi"]))
        print("    %-7s minus 0: n=%-3d %+.4f (SE %.4f)  two-sided p=%.3g" % (v, t["n"], t["mean"], t["se"], t["p"]))
    print("  Mixture against the mean of the pure values at 0 and at 1 (seeds with a loop alive at the fork tick in all three; descriptive):")
    ok = [s for s in SEEDS if all(any(r["seed"] == s and r["value"] == v and r["alive_at_fork"] for r in rows) for v in (0.0, 1.0, "mix"))]
    by = {(r["seed"], r["value"]): r for r in rows if r["alive_at_fork"]}
    for k in SHOCKS + ("none",):
        d = np.array([by[(s, "mix")]["cal"][k] - 0.5 * (by[(s, 0.0)]["cal"][k] + by[(s, 1.0)]["cal"][k]) for s in ok], float)
        t = contrast(d)
        print("    %-7s n=%-3d %+.4f (SE %.4f)  two-sided p=%.3g" % (k, t["n"], t["mean"], t["se"], t["p"]))
    d = np.array([by[(s, "mix")]["vi"] - 0.5 * (by[(s, 0.0)]["vi"] + by[(s, 1.0)]["vi"]) for s in ok], float)
    t = contrast(d)
    print("    %-7s n=%-3d %+.4f (SE %.4f)  two-sided p=%.3g" % ("vi", t["n"], t["mean"], t["se"], t["p"]))
    print("  THE RULE of the note, moving 1 against moving 0 on the share of forks alive at T:")
    met, lines, pair = rule(rows)
    for ln in lines:
        print(ln)
    return met, pair


def report():
    print("DEVELOPMENT ONLY. Exploration part C: is mobility a trade-off? The SR-1 setting, arm R, kind copy, first loops with early 0.5 and linking 0.5.")
    frozen = None
    for c in range(len(CONFIGS)):
        if not os.path.exists(out_path(c)):
            print("\nconfiguration %d, (move_below, move_cost) = %s: not run" % (c, CONFIGS[c]))
            continue
        met, pair = report_config(c)
        if met and frozen is None:
            frozen = (c, pair)
            print("\n  -> this is the first configuration that meets the precondition: frozen for H2b and F2.")
            break
    if frozen is None:
        ran = [c for c in range(len(CONFIGS)) if os.path.exists(out_path(c))]
        if len(ran) == len(CONFIGS):
            print("\nNo configuration met the precondition: mobility as built is not a trade-off in this model. H2b is not run; F2 uses (10, 1).")
        else:
            print("\nNo configuration run so far met the precondition.")
    return frozen


if __name__ == "__main__":
    only = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--only=")), None)
    if "--report-only" not in sys.argv:
        for c in ([only] if only is not None else range(len(CONFIGS))):
            m = run_config(c)
            print("configuration %d done in %.0f s" % (c, m["seconds"]), flush=True)
            if only is None:
                rows = json.load(open(out_path(c)))["rows"]
                if rule(rows)[0]:
                    break                                                  # the first that meets the rule is frozen; the others are not run
    report()
