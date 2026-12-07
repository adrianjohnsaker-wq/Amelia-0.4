"""Test F2 of the next stage (declared in the design note, "The next stage", before it was built or run): does the line of flight turn the
speed that a loop's own dissolution gives the circulation into opportunity? DEVELOPMENT SEEDS ONLY; nothing is registered or sealed. The
setting, the outcomes, the contrasts, the reading rules and the predictions F2.1 to F2.4 were written into the note before this was run;
after part C of the exploration had reported (and before any number of this test existed) the note added F2.5, a replication on fresh
seeds of what part C found (flight keeps the assemblage alive and busy), and the descriptive survival of forks printed at the end.
Not covered by the tests: the model and the measures it uses (the mobile world, the recomputing world, `loop_dissolution`, `entropy_account`)
are.

The F1 test with loops that can leave their cell: the SR-1 setting (geography 0.6, cascade 0.10, n_in 3, ambient 12, b 0.25, T = 6,000),
arms R, S and N, lam in {0, 0.10, 0.20}, 100 development seeds 701401-701500, forks at tick 5,000 of none and cull in R and S (four each).
Two conditions: FIXED, as in F1 (the loops cannot move), and FREE (mobility on, the moving of every loop 1 for ever, kind copy, early and
linking 0 so that the world is the fixed one if the loops do not move; move_below and move_cost as part C of the exploration froze them).
Every world is made to recompute its substrate, so that it keeps a record of where its loops stood. The arms, the values of lam and both
conditions of a seed share their random numbers. Per run, over ticks BURN..T-1 (1,000 .. 5,999): the entropy account, lifetime (censored at
T), links formed and births per loop-tick, connections per loop-tick (links that stood at least 100 ticks, over the whole run, per loop-tick of
the whole run), the breakdown under loops against elsewhere, and, among the free, the moves per loop-tick.

Run from the folder flow1:   python3 dev/extras/flight_test.py [--report-only] [--smoke]
(--smoke runs two seeds at T = 400 into a scratch file, only to see that the code paths run; its numbers mean nothing.)"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_measures as fx                                  # noqa: E402
import flow1_model as fm                                     # noqa: E402

OUT = os.path.join(ROOT, "dev", "flight_test.json")
SEEDS = list(range(701401, 701501))
LAMS = (0.0, 0.10, 0.20)
CONDITIONS = ("fixed", "free")
MOVE_BELOW, MOVE_COST = 10, 1                              # part C met its precondition at no configuration, so the note's default (10, 1) stands
ARMS = ("R", "S", "N")
FORK_ARMS = ("R", "S")
FORK_KINDS = ("none", "cull")
M = 4
MIN_STAND = 100                                              # a connection is a link that stood at least this many ticks
SMOKE = "--smoke" in sys.argv
T_RUN = 400 if SMOKE else 6000
FORK_AT = 300 if SMOKE else 5000
BURN = 100 if SMOKE else fx.BURN_IN


def base_params():
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.cascade, p.n_in, p.ambient, p.b) == (0.6, 0.10, 3, 12, 0.25)
    return p.with_(T=T_RUN)


def condition_params(cond):
    p = base_params()
    if cond == "fixed":
        return p
    return p.with_(traits=True, mobile=True, birth_kind="copy", early_span=14, link_span=6.0, move_below=MOVE_BELOW, move_cost=MOVE_COST, move_p=1.0)


def free_founders(p):
    return np.vstack([np.zeros((2, p.n0)), np.ones((1, p.n0))])                 # early 0, linking 0, moving 1


def per_loop_tick(num, loop_ticks):
    return float(num / loop_ticks) if loop_ticks > 0 else float("nan")


def evaluate(task):
    lam, seed = task
    rows = []
    for cond in CONDITIONS:
        p = condition_params(cond).with_(lam=lam)
        sub = fm.make_substrate(p, seed, keep_draws=True)
        for arm in ARMS:
            w = fm.World(sub, arm, online=True, founders=free_founders(p) if cond == "free" else None)
            forks = []
            while w.t < p.T:
                if w.t == FORK_AT and arm in FORK_ARMS and w.occ.any():
                    for kind in FORK_KINDS:
                        for j in range(M):
                            f = w.fork(kind, j)
                            while f.t < p.T:
                                f.step()
                            s = f.series
                            forks.append(dict(kind=kind, rep=j, loop_ticks=int(s["n_alive"][FORK_AT:].sum()), links=int(s["formed"][FORK_AT:].sum()),
                                              births=int(s["births"][FORK_AT:].sum()), alive=bool(s["n_alive"][-1] > 0)))
                w.step()
            s = w.series
            ages = np.concatenate([(w.t - w.lb[i][w.lnk[i]]) for i in (0, 1)])
            run = SimpleNamespace(series=s, params=p, link_lifetimes=np.array(w.link_lifetimes, dtype=np.int64), link_open_ages=ages)
            real = w.realised()
            lt_win = int(s["n_alive"][BURN:].sum())
            row = dict(cond=cond, lam=lam, seed=seed, arm=arm, lifetime=fx.lifetime(s["n_alive"]), alive=bool(s["n_alive"][-1] > 0),
                       loops_after_burn=bool(s["n_alive"][BURN:].any()), mean_loops=float(s["n_alive"][BURN:].mean()),
                       loop_ticks_window=lt_win, links_rate=per_loop_tick(int(s["formed"][BURN:].sum()), lt_win),
                       births_rate=per_loop_tick(int(s["births"][BURN:].sum()), lt_win),
                       connections_rate=per_loop_tick(fx.new_couplings(run, MIN_STAND), int(s["n_alive"].sum())),
                       flights=per_loop_tick(int(w.moves[BURN:].sum()), lt_win) if w.mobile else float("nan"),
                       account=fx.run_account(run, sub, burn_in=BURN), circ=fx.circulation(real, burn_in=BURN),
                       dissolution=fx.loop_dissolution(real, burn_in=BURN), forks=forks)
            rows.append(row)
    return rows


def run_all(workers=4, out=OUT, seeds=SEEDS):
    tasks = [(lam, s) for lam in LAMS for s in seeds]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(evaluate, tasks, chunksize=1))
    rows = [r for part in parts for r in part]
    meta = {"dev_only": True, "smoke": SMOKE, "lams": list(LAMS), "conditions": list(CONDITIONS), "move": [MOVE_BELOW, MOVE_COST], "seeds": [seeds[0], seeds[-1], len(seeds)], "arms": list(ARMS), "T": T_RUN,
            "burn_in": BURN, "fork_at": FORK_AT, "m": M, "min_stand": MIN_STAND, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    json.dump({"meta": meta, "rows": rows}, open(out, "w"))
    return meta


# ---------------------------------------------------------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------------------------------------------------------

def verdict(d, predicted_positive=True):
    """One-sided in the predicted direction at 0.05, no correction; 'CONTRADICTED' when the other way at two-sided 0.05."""
    one = fx.signflip_test(d, "greater" if predicted_positive else "less")
    two = fx.signflip_test(d, "two-sided")
    if (one["mean"] > 0) == predicted_positive and one["mean"] != 0 and one["p"] < 0.05:
        v = "supported"
    elif (one["mean"] > 0) != predicted_positive and one["mean"] != 0 and two["p"] < 0.05:
        v = "CONTRADICTED"
    else:
        v = "not distinguished"
    return one, two, v


def paired(a, b):
    common = sorted(set(a) & set(b))
    d = np.array([a[s] - b[s] for s in common], float)
    return d[np.isfinite(d)]


def line(label, d, predicted=True):
    """Print one paired contrast and return {v: verdict, mean, n}; v is 'descriptive' when no direction was predicted for it."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if len(d) < 2:
        print("    %-52s n=%d" % (label, len(d)))
        return dict(v="descriptive" if predicted is None else "not distinguished", mean=float("nan"), n=len(d))
    if predicted is None:                                       # descriptive: no direction was predicted for it
        two = fx.signflip_test(d, "two-sided")
        print("    %-52s n=%-3d %+11.5f (SE %.5f)  two-sided p=%-8.3g (descriptive)" % (label, two["n"], two["mean"], two["se"], two["p"]))
        return dict(v="descriptive", mean=two["mean"], n=two["n"])
    one, two, v = verdict(d, predicted)
    print("    %-52s n=%-3d %+11.5f (SE %.5f)  one-sided p=%-8.3g two-sided p=%-8.3g %-18s (80%% power at about %.5f)" % (
        label, one["n"], one["mean"], one["se"], one["p"], two["p"], v, 2.49 * one["se"]))
    return dict(v=v, mean=one["mean"], n=one["n"])


def interaction(by, arm, f, lam=0.20):
    """seed -> [f(lam, free) - f(0, free)] - [f(lam, fixed) - f(0, fixed)] in `arm`: how much more (or less) the rise with lam is among the free."""
    out = {}
    for s, r in by[("free", lam, arm)].items():
        try:
            out[s] = (f(r) - f(by[("free", 0.0, arm)][s])) - (f(by[("fixed", lam, arm)][s]) - f(by[("fixed", 0.0, arm)][s]))
        except KeyError:
            continue
    return out


def read_f2(v21, v22, v23, v24):
    """The reading declared in the design note, applied mechanically (the first rule that fits). Arguments are the verdicts.
    AMENDED after the result was read (the data and the tests are as they were): the note's rules do not cover F2.4 supported with only one of
    F2.2 and F2.3 supported (the first rule needs all three; the second needs F2.4 not supported), and the first version of this function, by
    the order of its rules, labelled that combination with the second rule's "flight helps, not through the circuit", which says F2.4 is not
    supported. The run (at commit 35ec561) printed that label; the function now says that the combination is not covered."""
    if v22 == "supported" and v23 == "supported" and v24 == "supported":
        return "line of flight"
    if (v22 == "supported") != (v23 == "supported") and v24 == "supported":
        return "not covered by the declared rules (F2.4 supported with only one of F2.2 and F2.3 supported)"
    if v22 == "supported" or v23 == "supported":
        return "flight helps, not through the circuit" + ("  (read with care: " + ", ".join(n for n, v in (("F2.2", v22), ("F2.3", v23)) if v == "CONTRADICTED") + " is contradicted)"
                                                         if "CONTRADICTED" in (v22, v23) else "")
    if "CONTRADICTED" in (v22, v23):
        return "flight makes it worse"
    return "flight does not make the speed opportunity"


def read_f25(v):
    """F2.5, the replication of part C. v: the four verdicts (a lifetime, b alive at T, c links per loop-tick, d births per loop-tick)."""
    if all(v[k] == "supported" for k in "abcd"):
        return "flight keeps the assemblage alive and busy"
    if v["a"] == "supported" and v["b"] == "supported":
        return "flight keeps the assemblage alive; per loop-tick it is not busier in both links and births"
    if "CONTRADICTED" in v.values():
        return "part C contradicted (at least one prediction goes the other way)"
    return "part C not replicated"


def report(path=OUT):
    data = json.load(open(path))
    rows, meta = data["rows"], data["meta"]
    lams = meta["lams"]
    by = {(r["cond"], r["lam"], r["arm"]): {} for r in rows}
    for r in rows:
        by[(r["cond"], r["lam"], r["arm"])][r["seed"]] = r
    col = lambda cond, lam, arm, f: {s: f(r) for s, r in by[(cond, lam, arm)].items()}          # noqa: E731
    print("DEVELOPMENT ONLY. Test F2, the line of flight: %d seeds (%d-%d), T = %d, burn-in %d, lam in %s, conditions %s, move_below %d, move_cost %d (%.0f s)%s" % (
        meta["seeds"][2], meta["seeds"][0], meta["seeds"][1], meta["T"], meta["burn_in"], lams, meta["conditions"], meta["move"][0], meta["move"][1],
        meta["seconds"], "   [SMOKE RUN]" if meta["smoke"] else ""))
    print("\ndescriptive: means over seeds (window = ticks %d..%d)" % (meta["burn_in"], meta["T"] - 1))
    print("    %-5s %-4s %-5s %7s %8s %8s %7s %8s %8s %9s | %8s %8s %8s %8s | %8s | %9s %9s" % (
        "cond", "arm", "lam", "sigma", "stock", "omega", "tau", "life", "alive T", "loops", "links/lt", "births/lt", "conn/lt", "capture", "flights/lt", "r_under", "r_else"))
    for cond in meta["conditions"]:
        for arm in ARMS:
            for lam in lams:
                rs = list(by[(cond, lam, arm)].values())
                nm = lambda f: float(np.nanmean([f(r) for r in rs]))                       # noqa: E731
                print("    %-5s %-4s %-5.2f %7.3f %8.1f %8.4f %7.2f %8.1f %8.2f %9.2f | %8.5f %8.5f %8.5f %8.3f | %8.4f | %9.5f %9.5f" % (
                    cond, arm, lam, nm(lambda r: r["account"]["sigma"]), nm(lambda r: r["account"]["stock"]), nm(lambda r: r["account"]["omega"]),
                    nm(lambda r: r["account"]["tau"]), nm(lambda r: r["lifetime"]), nm(lambda r: float(r["alive"])), nm(lambda r: r["mean_loops"]),
                    nm(lambda r: r["links_rate"]), nm(lambda r: r["births_rate"]), nm(lambda r: r["connections_rate"]), nm(lambda r: r["account"]["capture"]),
                    nm(lambda r: r["flights"]), nm(lambda r: r["dissolution"]["rate_under"]), nm(lambda r: r["dissolution"]["rate_elsewhere"])))
    print("    (links/lt, births/lt, conn/lt, flights/lt: per loop-tick; r_under / r_else: breakdowns per cell-tick under a loop / without one)")

    omega = lambda r: r["account"]["omega"]                                                   # noqa: E731
    conn = lambda r: r["connections_rate"]                                                    # noqa: E731
    life = lambda r: float(r["lifetime"])                                                     # noqa: E731
    print("\nF2.1  the coupling speeds the circulation among the free as it did among the fixed (omega(0.20) - omega(0), paired by seed; predicted positive)")
    r21 = {}
    for cond in meta["conditions"]:
        for arm in ("R", "S"):
            r21[(cond, arm)] = line("%s %s omega(0.20) - omega(0)" % (cond, arm), paired(col(cond, 0.20, arm, omega), col(cond, 0.0, arm, omega)))
    print("\nF2.2  flight turns speed into opportunity: in R the rise of connections per loop-tick from lam 0 to 0.20 is larger among the free (predicted positive)")
    r22 = line("R [conn(0.20) - conn(0)] free minus fixed", np.array(list(interaction(by, "R", conn).values()), float))
    for name, f in (("links per loop-tick", lambda r: r["links_rate"]), ("births per loop-tick", lambda r: r["births_rate"])):
        line("R %s: [(0.20) - (0)] free minus fixed" % name, np.array(list(interaction(by, "R", f).values()), float), predicted=None)
    for cond in meta["conditions"]:
        line("R conn %s: (0.20) - (0)" % cond, paired(col(cond, 0.20, "R", conn), col(cond, 0.0, "R", conn)), predicted=None)
    print("\nF2.3  the cost of lam in lifetime in R is smaller among the free (lifetime, censored at T; predicted positive)")
    r23 = line("R [life(0.20) - life(0)] free minus fixed", np.array(list(interaction(by, "R", life).values()), float))
    for cond in meta["conditions"]:
        line("R life %s: (0.20) - (0)" % cond, paired(col(cond, 0.20, "R", life), col(cond, 0.0, "R", life)), predicted=None)
    print("\nF2.4  place: F2.2 in R exceeds F2.2 in S (the double difference; predicted positive)")
    iR, iS = interaction(by, "R", conn), interaction(by, "S", conn)
    r24 = line("(R - S) of [conn(0.20) - conn(0)] free minus fixed", paired(iR, iS))
    line("S [conn(0.20) - conn(0)] free minus fixed", np.array(list(iS.values()), float), predicted=None)
    for name, f in (("links per loop-tick", lambda r: r["links_rate"]), ("births per loop-tick", lambda r: r["births_rate"]), ("lifetime", life)):
        line("S %s: [(0.20) - (0)] free minus fixed" % name, np.array(list(interaction(by, "S", f).values()), float), predicted=None)

    print("\nAlso reported (descriptive): the free against the fixed at lam = 0 and at 0.20 in R and S, and the loop of collapse (after a cull at tick %d)" % meta["fork_at"])
    for arm in ("R", "S"):
        for lam in (0.0, 0.20):
            for name, f in (("conn", conn), ("lifetime", life), ("omega", omega)):
                line("%s %s lam %.2f: free minus fixed" % (arm, name, lam), paired(col("free", lam, arm, f), col("fixed", lam, arm, f)), predicted=None)

    def fork_rate(r, kind, key):
        ok = [f for f in r["forks"] if f["kind"] == kind and f["loop_ticks"] > 0]
        return float(np.mean([f[key] / f["loop_ticks"] for f in ok])) if ok else float("nan")

    def excess(cond, lam, arm, key):
        return {s: fork_rate(r, "cull", key) - fork_rate(r, "none", key) for s, r in by[(cond, lam, arm)].items()}
    for arm in FORK_ARMS:
        for key in ("links", "births"):
            for cond in meta["conditions"]:
                line("%s %s [cull - none] %s per loop-tick: (0.20) - (0)" % (cond, arm, key), paired(excess(cond, 0.20, arm, key), excess(cond, 0.0, arm, key)), predicted=None)

    def fork_alive(r, kind):
        fs = [f for f in r["forks"] if f["kind"] == kind]
        return float(np.mean([f["alive"] for f in fs])) if fs else float("nan")
    print("\nAlso reported (descriptive): the share of runs alive at T, and of forks alive at T, in the worlds with a loop alive at the fork tick (means over seeds)")
    print("    %-5s %-4s %-5s %10s | %10s %10s" % ("cond", "arm", "lam", "runs alive", "none fork", "cull fork"))
    for cond in meta["conditions"]:
        for arm in FORK_ARMS:
            for lam in lams:
                rs = list(by[(cond, lam, arm)].values())
                fa = lambda kind: float(np.nanmean([fork_alive(r, kind) for r in rs]))        # noqa: E731
                print("    %-5s %-4s %-5.2f %10.3f | %10.3f %10.3f" % (cond, arm, lam, float(np.mean([r["alive"] for r in rs])), fa("none"), fa("cull")))
    for arm in FORK_ARMS:
        for kind in FORK_KINDS:
            line("%s %s forks alive at T: (0.20) - (0), free minus fixed" % (arm, kind),
                 np.array(list({s: (fork_alive(by[("free", 0.20, arm)][s], kind) - fork_alive(by[("free", 0.0, arm)][s], kind))
                                - (fork_alive(by[("fixed", 0.20, arm)][s], kind) - fork_alive(by[("fixed", 0.0, arm)][s], kind))
                                for s in by[("free", 0.20, arm)] if s in by[("free", 0.0, arm)] and s in by[("fixed", 0.20, arm)] and s in by[("fixed", 0.0, arm)]}.values()), float),
                 predicted=None)

    print("\nF2.5  flight keeps the assemblage alive and busy: at lam = 0 in R, free minus fixed, a replication of part C on fresh seeds (each predicted positive)")
    r25 = {}
    for key, label, f in (("a", "lifetime (censored at T)", life), ("b", "alive at T (0 or 1)", lambda r: float(r["alive"])),
                          ("c", "links per loop-tick", lambda r: r["links_rate"]), ("d", "births per loop-tick", lambda r: r["births_rate"])):
        r25[key] = line("F2.5(%s) R %s: free minus fixed" % (key, label), paired(col("free", 0.0, "R", f), col("fixed", 0.0, "R", f)))

    verdicts = [r21[("free", "R")]["v"], r22["v"], r23["v"], r24["v"]]
    print("\nverdicts: F2.1 (free, R) %s; F2.2 %s; F2.3 %s; F2.4 %s" % tuple(verdicts))
    print("READING, by the rules declared in the design note: %s" % read_f2(*verdicts))
    print("verdicts: F2.5 a %s; b %s; c %s; d %s" % tuple(r25[k]["v"] for k in "abcd"))
    print("READING of F2.5, by the rule declared in the design note: %s" % read_f25({k: r25[k]["v"] for k in "abcd"}))


if __name__ == "__main__":
    if SMOKE:
        out = os.path.join(os.environ.get("SMOKE_DIR", "/tmp"), "flight_test_smoke.json")
        print("smoke run:", run_all(out=out, seeds=SEEDS[:2]))
        report(out)
    else:
        if "--report-only" not in sys.argv:
            print("running %d values of lam x %d seeds x %d arms x %d conditions ..." % (len(LAMS), len(SEEDS), len(ARMS), len(CONDITIONS)), flush=True)
            print("done in %.0f s" % run_all()["seconds"])
        report()
