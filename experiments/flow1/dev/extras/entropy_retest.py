"""The retest of base materialism as entropy (the operator's amendment of 7 December 2026). DEVELOPMENT SEEDS ONLY; nothing is
registered or sealed. The rules and the predictions M1, E1-E4 were written into the design note ("Amendments of 7 December 2026")
before any arm of this was run. Not covered by the tests: the measures it uses (`circulation`, `entropy_account`, `run_account`) are.

Five settings, all at the SR-1 setting (geography 0.6, n_in 3, ambient 12, T = 6,000) except where stated:
  A0  cascade 0,    b 0.25      no transmission, the slowest circulation
  A1  cascade 0.10, b 0.25      SR-1 itself
  A2  cascade 0.20, b 0.25      stronger transmission
  B1  cascade 0,    b 0.318     the same bound-energy residence time as A1, no transmission
  B2  cascade 0,    b 0.394     the same as A2, no transmission
b in B1 and B2 was found by bisection on the substrate alone (mean tau_bound over the 20 substrates of seeds 700831-700850, burn-in
1,000 ticks), before any arm was run; `check_b_values` below recomputes the match. Arms R, S and N, 100 development seeds 700831-700930,
no forks, lifetime censored at T.

Run from the folder flow1:   python3 dev/extras/entropy_retest.py [--report-only]"""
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

OUT = os.path.join(ROOT, "dev", "entropy_retest.json")
SEEDS = list(range(700831, 700931))
MATCH_SEEDS = list(range(700831, 700851))
ARMS = ("R", "S", "N")
SETTINGS = {"A0": dict(cascade=0.0, b=0.25), "A1": dict(cascade=0.10, b=0.25), "A2": dict(cascade=0.20, b=0.25),
            "B1": dict(cascade=0.0, b=0.318), "B2": dict(cascade=0.0, b=0.394)}
MATCHES = {"B1": "A1", "B2": "A2"}


def base_params():
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.n_in, p.ambient, p.T) == (0.6, 3, 12, 6000)
    return p


def evaluate(task):
    name, kw, seed = task
    p = base_params().with_(**kw)
    sub = fm.make_substrate(p, seed)
    out = {"circ": dict(fx.circulation(sub), follow_excess=fx.substrate_stats(sub, n_perm=2)["follow_excess"]), "rows": []}
    for arm in ARMS:
        run = fm.run_arm(sub, arm)
        s = run.series
        out["rows"].append(dict(setting=name, seed=seed, arm=arm, lifetime=fx.lifetime(s["n_alive"]), alive=bool(s["n_alive"][-1] > 0),
                                new_couplings=fx.new_couplings(run, 100), links_formed=int(s["formed"].sum()), births=int(s["births"].sum()),
                                uptake=int(s["uptake"].sum()), released=int(s["released"].sum()), account=fx.run_account(run, sub)))
    out.update(setting=name, seed=seed)
    return out


def run_all(workers=4):
    tasks = [(name, kw, s) for name, kw in SETTINGS.items() for s in SEEDS]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(evaluate, tasks, chunksize=1))
    rows = [r for part in parts for r in part["rows"]]
    circ = [dict(part["circ"], setting=part["setting"], seed=part["seed"]) for part in parts]
    meta = {"dev_only": True, "settings": SETTINGS, "seeds": [SEEDS[0], SEEDS[-1], len(SEEDS)], "arms": list(ARMS), "burn_in": fx.BURN_IN,
            "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
    json.dump({"meta": meta, "rows": rows, "circ": circ}, open(OUT, "w"))
    return meta


def check_b_values():
    """The b values of B1 and B2 against the mean tau_bound of A1 and A2 on the 20 matching substrates."""
    p = base_params()
    mean_tau = lambda kw: float(np.mean([fx.circulation(fm.make_substrate(p.with_(**kw), s))["tau_bound"] for s in MATCH_SEEDS]))   # noqa: E731
    for b_name, a_name in MATCHES.items():
        a, b = mean_tau(SETTINGS[a_name]), mean_tau(SETTINGS[b_name])
        print("  %s matches %s: mean tau_bound %.3f against %.3f (%+.2f%%)" % (b_name, a_name, b, a, 100 * (b / a - 1)))


def read(d, mean, p_one, p_two):
    if mean > 0 and p_one < 0.05:
        return "supported"
    if mean < 0 and p_two < 0.05:
        return "CONTRADICTED"
    return "not distinguished"


def report(path=OUT):
    data = json.load(open(path))
    rows, circ = data["rows"], data["circ"]
    names = list(SETTINGS)
    T = 6000
    by = {n: {a: {r["seed"]: r for r in rows if r["setting"] == n and r["arm"] == a} for a in ARMS} for n in names}
    cs = {n: {c["seed"]: c for c in circ if c["setting"] == n} for n in names}
    print("DEVELOPMENT ONLY. The retest of base materialism as entropy: %d seeds (%d-%d), arms R, S, N, T = %d, burn-in %d (%.0f s)" % (
        data["meta"]["seeds"][2], data["meta"]["seeds"][0], data["meta"]["seeds"][1], T, data["meta"]["burn_in"], data["meta"]["seconds"]))
    print("\nM1  the substrate's circulation (mean over seeds)")
    print("    %-4s %-8s %-6s %9s %11s %10s %11s %14s" % ("", "cascade", "b", "freed/tick", "tau_bound", "omega_bound", "mean level", "follow_excess"))
    m = {}
    for n in names:
        v = {k: float(np.mean([cs[n][s][k] for s in SEEDS])) for k in ("freed", "tau_bound", "omega_bound", "mean_level", "follow_excess")}
        m[n] = v
        print("    %-4s %-8.2f %-6.3f %9.3f %11.3f %10.4f %11.3f %14.3f" % (n, SETTINGS[n]["cascade"], SETTINGS[n]["b"], v["freed"], v["tau_bound"],
                                                                         v["omega_bound"], v["mean_level"], v["follow_excess"]))
    ok_a = (m["A0"]["tau_bound"] > m["A1"]["tau_bound"] > m["A2"]["tau_bound"] and m["A0"]["follow_excess"] < m["A1"]["follow_excess"] < m["A2"]["follow_excess"]
            and all(abs(m[n]["freed"] / m["A0"]["freed"] - 1) < 0.01 for n in ("A1", "A2")))
    ok_b = all(abs(m[n]["follow_excess"]) < 0.02 for n in ("B1", "B2"))
    print("    M1 %s (A: tau falls, follow_excess rises, freed within 1%%: %s; B: follow_excess within 0.02 of 0: %s)" % (
        "supported" if ok_a and ok_b else "NOT supported", ok_a, ok_b))
    print("    b matched to the cascade settings on these seeds: B1/A1 tau %.3f/%.3f, B2/A2 %.3f/%.3f" % (
        m["B1"]["tau_bound"], m["A1"]["tau_bound"], m["B2"]["tau_bound"], m["A2"]["tau_bound"]))

    print("\nE1  arm N across the settings (per seed: lifetime, uptake, births, links formed and new couplings all equal)")
    same = sum(len({(by[n]["N"][s]["lifetime"], by[n]["N"][s]["uptake"], by[n]["N"][s]["births"], by[n]["N"][s]["links_formed"],
                     by[n]["N"][s]["new_couplings"]) for n in names}) == 1 for s in SEEDS)
    print("    identical in %d of %d seeds: E1 %s" % (same, len(SEEDS), "supported" if same == len(SEEDS) else "NOT supported"))

    print("\nrestricted mean lifetime (ticks, censored at %d), mean (SE), and runs alive at T" % T)
    print("    %-4s " % "" + " ".join("%-26s" % a for a in ARMS))
    for n in names:
        cells = []
        for a in ARMS:
            v = np.array([by[n][a][s]["lifetime"] for s in SEEDS], float)
            cells.append("%7.1f (%5.1f)  alive %3d" % (v.mean(), v.std(ddof=1) / np.sqrt(len(v)), sum(by[n][a][s]["alive"] for s in SEEDS)))
        print("    %-4s " % n + " ".join("%-26s" % c for c in cells))

    def diff(a_set, a_arm, b_set, b_arm):
        return np.array([by[a_set][a_arm][s]["lifetime"] - by[b_set][b_arm][s]["lifetime"] for s in SEEDS], float)

    def contrast(label, d):
        one, two = fx.signflip_test(d, "greater"), fx.signflip_test(d, "two-sided")
        print("    %-44s %+8.1f (SE %5.1f)  one-sided p=%-9.3g two-sided p=%-9.3g  %s  (80%% power at about %.0f)" % (
            label, one["mean"], one["se"], one["p"], two["p"], read(d, one["mean"], one["p"], two["p"]), 2.49 * one["se"]))

    print("\nE2-E4  paired by seed, lifetime differences")
    contrast("E2  R(A1) - R(A0)", diff("A1", "R", "A0", "R"))
    contrast("E2  R(A2) - R(A1)", diff("A2", "R", "A1", "R"))
    contrast("E3  R(A1) - R(B1)", diff("A1", "R", "B1", "R"))
    contrast("E3  R(A2) - R(B2)", diff("A2", "R", "B2", "R"))
    contrast("E4  (R-S)(A2) - (R-S)(A0)", diff("A2", "R", "A2", "S") - diff("A0", "R", "A0", "S"))
    print("    descriptive, no prediction:")
    for label, d in (("R(A2) - R(A0)", diff("A2", "R", "A0", "R")), ("R(B1) - R(A0)  speed alone", diff("B1", "R", "A0", "R")),
                     ("R(B2) - R(A0)  speed alone", diff("B2", "R", "A0", "R")), ("S(A2) - S(A0)", diff("A2", "S", "A0", "S")),
                     ("S(B2) - S(A0)", diff("B2", "S", "A0", "S")), ("(R-S)(A0)", diff("A0", "R", "A0", "S")), ("(R-S)(A1)", diff("A1", "R", "A1", "S")),
                     ("(R-S)(A2)", diff("A2", "R", "A2", "S")), ("(R-S)(B1)", diff("B1", "R", "B1", "S")), ("(R-S)(B2)", diff("B2", "R", "B2", "S"))):
        two = fx.signflip_test(d, "two-sided")
        print("    %-44s %+8.1f (SE %5.1f)  two-sided p=%.3g" % (label, two["mean"], two["se"], two["p"]))

    print("\nthe entropy account of each run (mean over seeds; window = ticks %d..%d)" % (data["meta"]["burn_in"], T - 1))
    print("    %-4s %-3s %8s %9s %8s %7s %11s %9s %8s" % ("", "arm", "sigma", "stock", "omega", "tau", "through", "loop_share", "capture"))
    for n in names:
        for a in ARMS:
            acc = {k: float(np.mean([by[n][a][s]["account"][k] for s in SEEDS])) for k in ("sigma", "stock", "omega", "tau", "through", "loop_share", "capture")}
            print("    %-4s %-3s %8.3f %9.1f %8.4f %7.2f %11.3f %9.3f %8.3f" % (n, a, acc["sigma"], acc["stock"], acc["omega"], acc["tau"],
                                                                            acc["through"], acc["loop_share"], acc["capture"]))
    print("    (runs in which the loops are gone for part of the window count their zeros: the shares are over the whole window)")
    post_hoc(by)


def post_hoc(by):
    """Written after the lifetime contrasts were read; not declared before the run. The share of the free supply that loops take
    (capture), the share of the entropy production that passes through loops, and the circulation speed of the whole account, compared
    between settings over the seeds in which a loop is alive at T in both (so that no zero-loop tick is in either window), paired by seed."""
    pairs = (("A1", "A0"), ("A2", "A0"), ("B1", "A0"), ("B2", "A0"), ("A1", "B1"), ("A2", "B2"))
    print("\npost hoc (written after the lifetime contrasts were read, not declared before the run): paired by seed, over the seeds with a loop alive at T in both")
    for arm in ("R", "S"):
        for key in ("capture", "loop_share", "omega"):
            print("    arm %s, %s" % (arm, key))
            for a, b in pairs:
                d = np.array([by[a][arm][s]["account"][key] - by[b][arm][s]["account"][key] for s in SEEDS if by[a][arm][s]["alive"] and by[b][arm][s]["alive"]])
                t = fx.signflip_test(d, "two-sided")
                print("      %s - %s  n=%3d  %+8.4f (SE %.4f)  two-sided p=%.3g" % (a, b, len(d), t["mean"], t["se"], t["p"]))
    print("    R minus S, capture, by setting (alive at T in both)")
    for n in SETTINGS:
        d = np.array([by[n]["R"][s]["account"]["capture"] - by[n]["S"][s]["account"]["capture"] for s in SEEDS if by[n]["R"][s]["alive"] and by[n]["S"][s]["alive"]])
        t = fx.signflip_test(d, "two-sided")
        print("      %s  n=%3d  %+8.4f (SE %.4f)  two-sided p=%.3g" % (n, len(d), t["mean"], t["se"], t["p"]))


if __name__ == "__main__":
    if "--report-only" not in sys.argv:
        print("b values against the cascade settings:")
        check_b_values()
        print("running %d settings x %d seeds x %d arms ..." % (len(SETTINGS), len(SEEDS), len(ARMS)), flush=True)
        print("done in %.0f s" % run_all()["seconds"])
    report()
