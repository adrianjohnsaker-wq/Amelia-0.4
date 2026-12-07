"""Descriptive, development seeds only: is R's higher viability index than S's, at the calibrated strengths, a matter of size?

R and S have the same supply, but R has more loops at the fork tick (a median of 18 against 12 in the primary run at the SR-1 setting),
and the rank correlation of the viability index with the number of loops at the fork tick is 0.53 there (0.19 at the fixed strengths of
the second version). No prediction was written before this was run: the question came from a first look at those numbers. Two comparisons,
both outside the pre-declared analysis; neither is a registered test and neither is covered by the tests:

  (1) paired by seed: R minus S over the seeds in which both arms have a loop alive at the fork tick and the two loop counts are within
      3 (and within 5) of each other. The sign-flip test is the primary's (flow1_measures.signflip_test, two-sided).
  (2) unpaired, every run with a loop alive at the fork tick, in four strata cut at the quartiles of the pooled loop count. The difference
      between R and S within a stratum is averaged over the strata with the weights nR*nS/(nR+nS) (a stratum with only one arm is dropped),
      and the arm labels are permuted within the strata 20,000 times (seed 0) for a two-sided p.

Run from the folder flow1:   python3 dev/extras/size_match_vi.py [dev/primary_p2_setting.json]"""
import os
import sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_measures as fx
import flow1_model as fmod
import flow1_probe as fp

COMPONENTS = ("VI",) + tuple(fmod.PERTURBATIONS)          # none, cull, starve, thin, shift


def value(row, key):
    return row["vi"] if key == "VI" else row["vi_profile"][key]


def stratified(a, b, strata, n_perm=20000, seed=0):
    """a, b: values of R and S; strata: the stratum of each run in a then b. Weighted mean difference R - S and the permutation p."""
    a, b, strata = np.asarray(a, float), np.asarray(b, float), np.asarray(strata)
    n_a = len(a)
    vals = np.concatenate([a, b])
    arm = np.concatenate([np.ones(n_a, bool), np.zeros(len(b), bool)])
    keep = [k for k in np.unique(strata) if arm[strata == k].any() and (~arm)[strata == k].any()]

    def stat(arm_):
        num = den = 0.0
        for k in keep:
            m = strata == k
            x, y = vals[m & arm_], vals[m & ~arm_]
            w = len(x) * len(y) / (len(x) + len(y))
            num += w * (x.mean() - y.mean())
            den += w
        return num / den

    obs = stat(arm)
    rng = np.random.default_rng(seed)
    idx = {k: np.flatnonzero(strata == k) for k in keep}
    hits = 0
    for _ in range(n_perm):
        sh = arm.copy()
        for k in keep:
            sh[idx[k]] = rng.permutation(arm[idx[k]])
        hits += abs(stat(sh)) >= abs(obs) - 1e-12
    return obs, (hits + 1) / (n_perm + 1), keep


def main(path):
    data = fp.load(path)
    by = {a: {r["seed"]: r for r in data["rows"] if r["arm"] == a} for a in ("R", "S")}
    have = lambda r: r.get("vi") is not None                  # noqa: E731
    both = [s for s in sorted(by["R"]) if have(by["R"][s]) and have(by["S"][s])]
    print("DEVELOPMENT ONLY. %s: R minus S on the viability index and its profile, with the size at the fork tick taken into account" % path)
    print("strengths:", fp._doses_text(data["meta"]["fork"]))
    nr = np.array([by["R"][s]["n_alive_t0"] for s in both])
    ns = np.array([by["S"][s]["n_alive_t0"] for s in both])
    print("\n%d seeds with a loop alive at the fork tick in both arms: loops at the fork tick, median R %g, S %g (mean %.1f, %.1f)" % (
        len(both), np.median(nr), np.median(ns), nr.mean(), ns.mean()))
    print("\n(1) paired, seeds with the two loop counts within a tolerance")
    print("    %-6s %-4s " % ("within", "n") + " ".join("%-22s" % c for c in COMPONENTS))
    for tol in (None, 5, 3):
        m = np.ones(len(both), bool) if tol is None else np.abs(nr - ns) <= tol
        cells = []
        for c in COMPONENTS:
            d = np.array([value(by["R"][s], c) - value(by["S"][s], c) for s in both])[m]
            t = fx.signflip_test(d, "two-sided")
            cells.append("%+.3f (%.3f) p=%-8.3g" % (t["mean"], t["se"], t["p"]))
        print("    %-6s %-4d " % ("any" if tol is None else tol, m.sum()) + " ".join(cells))
    allr = {a: [r for r in by[a].values() if have(r)] for a in ("R", "S")}
    pooled = np.array([r["n_alive_t0"] for a in ("R", "S") for r in allr[a]], float)
    edges = np.quantile(pooled, [0.25, 0.5, 0.75])
    stratum = lambda r: int(np.searchsorted(edges, r["n_alive_t0"], side="left"))     # noqa: E731
    sa = [stratum(r) for r in allr["R"]]
    sb = [stratum(r) for r in allr["S"]]
    print("\n(2) unpaired, every run with a loop alive at the fork tick (R %d, S %d), strata at the pooled quartiles of the loop count %s" % (
        len(allr["R"]), len(allr["S"]), np.round(edges, 1).tolist()))
    print("    stratum   R runs  S runs   mean VI R   mean VI S   R minus S")
    for k in range(4):
        x = [r["vi"] for r, s in zip(allr["R"], sa) if s == k]
        y = [r["vi"] for r, s in zip(allr["S"], sb) if s == k]
        print("    %-9d %6d %7d %11s %11s %11s" % (k, len(x), len(y), "%.3f" % np.mean(x) if x else "-", "%.3f" % np.mean(y) if y else "-",
                                                   "%+.3f" % (np.mean(x) - np.mean(y)) if x and y else "-"))
    print("    stratified (weights nR*nS/(nR+nS)), permutation p over 20,000 relabellings within strata:")
    for c in COMPONENTS:
        a = [value(r, c) for r in allr["R"]]
        b = [value(r, c) for r in allr["S"]]
        raw = np.mean(a) - np.mean(b)
        obs, p, keep = stratified(a, b, sa + sb)
        print("      %-6s  unstratified %+.3f   stratified %+.3f   p = %.4g   (%d strata)" % (c, raw, obs, p, len(keep)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dev", "primary_p2_setting.json"))
