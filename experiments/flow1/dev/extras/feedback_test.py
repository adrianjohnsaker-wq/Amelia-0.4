"""Test F1 of the approved proposals of 7 December 2026: does a loop's own dissolution feed back? DEVELOPMENT SEEDS ONLY; nothing is
registered or sealed. The setting, the outcomes, the contrasts, the verdict rules and the predictions F1.1 to F1.5 were written into the
design note ("The approved proposals", under "Amendments of 7 December 2026") before any run with lam above 0. Not covered by the tests:
the model and the measures it uses (the recomputing world, `loop_dissolution`, `entropy_account`) are.

The SR-1 setting (geography 0.6, cascade 0.10, n_in 3, ambient 12, b 0.25, T = 6,000), arms R, S and N, lam in {0, 0.05, 0.10, 0.20},
100 development seeds 700101-700200. Every world is made to recompute its substrate (also at lam = 0, where that reproduces the
precomputed one exactly) so that it keeps a record of where its loops stood. The arms and the values of lam of a seed share one set of
random numbers. Per run, over ticks BURN..T-1 (1,000 .. 5,999): the entropy account, lifetime (censored at T), links formed and births per
loop-tick, connections per loop-tick (links that stood at least 100 ticks, over the whole run, per loop-tick of the whole run), and the
breakdown under loops against elsewhere. In arms R and S, from tick 5,000, four forks of each of none and cull, run to the horizon:
links and births per loop-tick over the 1,000 ticks that follow (the mean over the forks that have a loop-tick).

Run from the folder flow1:   python3 dev/extras/feedback_test.py [--report-only] [--smoke]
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

OUT = os.path.join(ROOT, "dev", "feedback_test.json")
SEEDS = list(range(700101, 700201))
LAMS = (0.0, 0.05, 0.10, 0.20)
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


def per_loop_tick(num, loop_ticks):
    return float(num / loop_ticks) if loop_ticks > 0 else float("nan")


def evaluate(task):
    lam, seed = task
    p = base_params().with_(lam=lam)
    sub = fm.make_substrate(p, seed, keep_draws=True)
    rows = []
    for arm in ARMS:
        w = fm.World(sub, arm, online=True)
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
                                          births=int(s["births"][FORK_AT:].sum())))
            w.step()
        s = w.series
        ages = np.concatenate([(w.t - w.lb[i][w.lnk[i]]) for i in (0, 1)])
        run = SimpleNamespace(series=s, params=p, link_lifetimes=np.array(w.link_lifetimes, dtype=np.int64), link_open_ages=ages)
        real = w.realised()
        lt_win = int(s["n_alive"][BURN:].sum())
        row = dict(lam=lam, seed=seed, arm=arm, lifetime=fx.lifetime(s["n_alive"]), alive=bool(s["n_alive"][-1] > 0),
                   loops_after_burn=bool(s["n_alive"][BURN:].any()), mean_loops=float(s["n_alive"][BURN:].mean()),
                   loop_ticks_window=lt_win, links_rate=per_loop_tick(int(s["formed"][BURN:].sum()), lt_win),
                   births_rate=per_loop_tick(int(s["births"][BURN:].sum()), lt_win),
                   connections_rate=per_loop_tick(fx.new_couplings(run, MIN_STAND), int(s["n_alive"].sum())),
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
    meta = {"dev_only": True, "smoke": SMOKE, "lams": list(LAMS), "seeds": [seeds[0], seeds[-1], len(seeds)], "arms": list(ARMS), "T": T_RUN,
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
    if len(d) < 2:
        print("    %-52s n=%d" % (label, len(d)))
        return
    if predicted is None:                                       # descriptive: no direction was predicted for it
        two = fx.signflip_test(d, "two-sided")
        print("    %-52s n=%-3d %+11.5f (SE %.5f)  two-sided p=%-8.3g (descriptive)" % (label, two["n"], two["mean"], two["se"], two["p"]))
        return
    one, two, v = verdict(d, predicted)
    print("    %-52s n=%-3d %+11.5f (SE %.5f)  one-sided p=%-8.3g two-sided p=%-8.3g %-18s (80%% power at about %.5f)" % (
        label, one["n"], one["mean"], one["se"], one["p"], two["p"], v, 2.49 * one["se"]))


def report(path=OUT):
    data = json.load(open(path))
    rows, meta = data["rows"], data["meta"]
    lams = meta["lams"]
    by = {(r["lam"], r["arm"]): {} for r in rows}
    for r in rows:
        by[(r["lam"], r["arm"])][r["seed"]] = r
    col = lambda lam, arm, f: {s: f(r) for s, r in by[(lam, arm)].items()}          # noqa: E731
    print("DEVELOPMENT ONLY. Test F1, the feedback: %d seeds (%d-%d), T = %d, burn-in %d, lam in %s (%.0f s)%s" % (
        meta["seeds"][2], meta["seeds"][0], meta["seeds"][1], meta["T"], meta["burn_in"], lams, meta["seconds"], "   [SMOKE RUN]" if meta["smoke"] else ""))
    print("\ndescriptive: means over seeds (window = ticks %d..%d)" % (meta["burn_in"], meta["T"] - 1))
    print("    %-4s %-5s %7s %8s %8s %7s %8s %8s %9s | %8s %8s %8s %8s | %9s %9s %9s %7s" % (
        "arm", "lam", "sigma", "stock", "omega", "tau", "life", "alive T", "loops", "links/lt", "births/lt", "conn/lt", "capture", "r_under", "r_else", "share/occ", "omega_b"))
    for arm in ARMS:
        for lam in lams:
            rs = list(by[(lam, arm)].values())
            nm = lambda f: float(np.nanmean([f(r) for r in rs]))                       # noqa: E731
            so = [r["dissolution"]["share_under"] / r["dissolution"]["occupied"] for r in rs if r["dissolution"]["occupied"] > 0]
            print("    %-4s %-5.2f %7.3f %8.1f %8.4f %7.2f %8.1f %8.2f %9.2f | %8.5f %8.5f %8.5f %8.3f | %9.5f %9.5f %9.3f %7.4f" % (
                arm, lam, nm(lambda r: r["account"]["sigma"]), nm(lambda r: r["account"]["stock"]), nm(lambda r: r["account"]["omega"]),
                nm(lambda r: r["account"]["tau"]), nm(lambda r: r["lifetime"]), nm(lambda r: float(r["alive"])), nm(lambda r: r["mean_loops"]),
                nm(lambda r: r["links_rate"]), nm(lambda r: r["births_rate"]), nm(lambda r: r["connections_rate"]), nm(lambda r: r["account"]["capture"]),
                nm(lambda r: r["dissolution"]["rate_under"]), nm(lambda r: r["dissolution"]["rate_elsewhere"]),
                float(np.mean(so)) if so else float("nan"), nm(lambda r: r["circ"]["omega_bound"])))
    print("    (links/lt, births/lt, conn/lt: per loop-tick; r_under / r_else: breakdowns per cell-tick under a loop / without one; share/occ: the share of")
    print("     events under loops over the share of cells with a loop; omega_b: the circulation speed of the world's own bound form)")

    print("\nF1.1  the coupling speeds the circulation (omega(lam) - omega(0), paired by seed; predicted positive)")
    for arm in ("R", "S"):
        for lam in lams[1:]:
            line("%s omega(%.2f) - omega(0)" % (arm, lam), paired(col(lam, arm, lambda r: r["account"]["omega"]), col(0.0, arm, lambda r: r["account"]["omega"])))
        line("%s omega(0.20) - omega(0.05)" % arm, paired(col(0.20, arm, lambda r: r["account"]["omega"]), col(0.05, arm, lambda r: r["account"]["omega"])))
    for lam in lams[1:]:
        quiet = [s for s, r in by[(lam, "N")].items() if not r["loops_after_burn"] and not by[(0.0, "N")][s]["loops_after_burn"]]
        diffs = [by[(lam, "N")][s]["account"]["omega"] - by[(0.0, "N")][s]["account"]["omega"] for s in quiet]
        others = [s for s in by[(lam, "N")] if s not in set(quiet)]
        print("    N omega(%.2f) - omega(0) in the %d seeds with no loop standing after the burn-in at either: largest |difference| %.3g (must be 0); other seeds: %d" % (
            lam, len(quiet), max((abs(x) for x in diffs), default=float("nan")), len(others)))

    print("\nF1.2  in arm R a loop's own dissolution is its opportunity (lam = 0.20 minus 0; predicted positive; the other lam descriptive)")
    for name, f in (("connections per loop-tick", lambda r: r["connections_rate"]), ("links per loop-tick", lambda r: r["links_rate"]),
                    ("births per loop-tick", lambda r: r["births_rate"])):
        for lam in (0.05, 0.10, 0.20):
            line("R %s (%.2f) - (0)" % (name, lam), paired(col(lam, "R", f), col(0.0, "R", f)), predicted=True if lam == 0.20 else None)

    print("\nF1.3  in arm R survival rises with lam (lifetime, censored at T; predicted positive)")
    life = lambda r: float(r["lifetime"])                                              # noqa: E731
    for lam in (0.05, 0.10, 0.20):
        line("R lifetime(%.2f) - (0)" % lam, paired(col(lam, "R", life), col(0.0, "R", life)), predicted=True if lam == 0.20 else None)
    gap = lambda lam: {s: by[(lam, "R")][s]["lifetime"] - by[(lam, "S")][s]["lifetime"] for s in by[(lam, "R")] if s in by[(lam, "S")]}   # noqa: E731
    line("(R - S)(0.20) - (R - S)(0) on lifetime", paired(gap(0.20), gap(0.0)))

    print("\nF1.4  the speed reading against the territory reading: the same contrasts in arm S (lam = 0.20 minus 0; the speed reading predicts positive)")
    for name, f in (("connections per loop-tick", lambda r: r["connections_rate"]), ("links per loop-tick", lambda r: r["links_rate"]),
                    ("births per loop-tick", lambda r: r["births_rate"]), ("lifetime", life)):
        line("S %s (0.20) - (0)" % name, paired(col(0.20, "S", f), col(0.0, "S", f)))

    print("\nF1.5  the loop of collapse: after a cull at tick %d, [cull - none] of links and births per loop-tick, lam = 0.20 minus 0 (arm R predicted positive; S a comparator)" % meta["fork_at"])

    def fork_rate(r, kind, key):
        ok = [f for f in r["forks"] if f["kind"] == kind and f["loop_ticks"] > 0]
        return float(np.mean([f[key] / f["loop_ticks"] for f in ok])) if ok else float("nan")

    def excess(lam, arm, key):
        return {s: fork_rate(r, "cull", key) - fork_rate(r, "none", key) for s, r in by[(lam, arm)].items()}
    for arm in FORK_ARMS:
        for key in ("links", "births"):
            for lam in lams:
                v = [x for x in excess(lam, arm, key).values() if np.isfinite(x)]
                print("    %s %-6s lam %.2f: [cull - none] per loop-tick, mean over %d seeds with both: %+.5f" % (arm, key, lam, len(v), float(np.mean(v)) if v else float("nan")))
            line("%s [cull - none] %s per loop-tick: (0.20) - (0)" % (arm, key), paired(excess(0.20, arm, key), excess(0.0, arm, key)), predicted=True if arm == "R" else None)


if __name__ == "__main__":
    if SMOKE:
        out = os.path.join(os.environ.get("SMOKE_DIR", "/tmp"), "feedback_test_smoke.json")
        print("smoke run:", run_all(out=out, seeds=SEEDS[:2]))
        report(out)
    else:
        if "--report-only" not in sys.argv:
            print("running %d values of lam x %d seeds x %d arms ..." % (len(LAMS), len(SEEDS), len(ARMS)), flush=True)
            print("done in %.0f s" % run_all()["seconds"])
        report()
