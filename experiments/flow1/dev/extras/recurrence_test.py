"""Test H1 of proposal 2 of 7 December 2026 (recurrence with difference): when the loops are shocked, do those born to several parents, with
variation, outlast those born as exact copies, and does the gain go when the shocks do? DEVELOPMENT SEEDS ONLY; nothing is registered or
sealed. The setting, the outcomes, the contrasts, the reading rules and the predictions H1.1 to H1.6 were written into the design note ("Test H1,
declared before it was run", under "Amendments of 7 December 2026") before this was run on any seed of 700301-700500; those 200 seeds are the
whole of the test, and none is added after the result is read. Not covered by the tests: the model it uses (traits, kinds of birth, forks) is;
this script's forks that set every loop's traits to their mean, or that freeze the children's inheritance, are checked only by selfcheck()
below, which runs at the start of every run.

The SR-1 setting of dev/frozen_params.json, arm R, traits on (early span 14, linking span 6), first loops with all traits 0 (so that the kind
copy is the model of record bit for bit), mu 0.5 and step 0.25 for the kinds one and several, T = 6,000. Per seed the three kinds of birth (copy,
one, several) share the substrate and the first loops and differ only in how a child's traits come from its parents (the draws of the
inheritance stream are the same whatever the kind). At tick 5,000 every world with a loop alive is forked 8 times at each of none, cull,
starve, thin and shift, in these batteries:
  cal    the strengths of the primary run (cull 0.95, starve 0.98, thin 0.20, shift 1.0): the share of forks with a loop alive at T per
         perturbation, and `viability_index` over cull, starve, thin and shift;
  half   half those strengths (cull 0.475, starve 0.49, thin 0.10, shift two rows), the same read;
  hom    for the kinds one and several: the calibrated battery with the traits of every loop alive after the perturbation set to the mean over
         the loops alive at the fork tick (diversity taken out at a fixed mean);
  frz    the same battery with children copying their parents exactly from the fork on (no new difference is made);
  hfz    both.
A replicate has the same random numbers as its twin in the plain battery, so a pair differs in the traits alone. The main run goes on to T
(lifetime, loops alive at T, births, links, the traits' mean and variance at the fork tick).

Every contrast is paired by seed, tested with the sign-flip test (one-sided at 0.05 in the predicted direction, no correction for the number of
tests; CONTRADICTED when it goes the other way at two-sided 0.05) and printed with the effect 80% power would need. The report ends with the
reading that the design note declared, applied mechanically by read_h1().

Variants (--variant=NAME, default h1, which is the test as it was run and declared): h1, seeds 700301-700500, first loops at 0; h2a, the same from
the middle (first loops with both traits at 0.5), seeds 701001-701200; h2b, the same with mobility as a third trait (moving; first loops at 0.5 in all
three; the configuration and the pair of perturbations that part C of the exploration froze), seeds 701201-701400. h2a and h2b were declared in the
design note ("The next stage") before they were run. In h2b every fork of the calibrated battery also records the mean moving of the loops alive at T.

Run from the folder flow1:   python3 dev/extras/recurrence_test.py [--variant=h2a] [--report-only] [--smoke]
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
VARIANTS = {                                                       # name: (first seed, last seed, the traits of the first loops, data file, label)
    "h1": (700301, 700500, "neutral", "recurrence_test", "H1"),
    "h2a": (701001, 701200, "mid", "recurrence_test_h2a", "H2a"),
    "h2b": (701201, 701400, "mid", "recurrence_test_h2b", "H2b"),
}
VARIANT = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--variant=")), "h1")
if VARIANT not in VARIANTS:
    raise SystemExit("unknown variant %r; the variants are %s" % (VARIANT, ", ".join(VARIANTS)))
_FIRST, _LAST, FOUNDERS, _FILE, LABEL = VARIANTS[VARIANT]
OUT = os.path.join(ROOT, "dev", _FILE + ("_smoke" if SMOKE else "") + ".json")
SEEDS = list(range(_FIRST, _FIRST + 2 if SMOKE else _LAST + 1))
MOBILE = VARIANT == "h2b"
MOVE = dict(move_below=None, move_cost=None)                     # h2b: frozen by part C of the exploration (set before h2b is run)
PAIR = (None, None)                                               # h2b: the perturbation where moving 1 was best, and the one where moving 0 was
T_RUN = 400 if SMOKE else 6000
FORK_AT = 300 if SMOKE else 5000
BURN = 100 if SMOKE else fx.BURN_IN
M = 2 if SMOKE else 8
KINDS = fm.BIRTH_KINDS
PERT = fm.PERTURBATIONS
CAL = {"cull": 0.95, "starve": 0.98, "thin": 0.20, "shift": 1.0}
HALF = {"cull": 0.475, "starve": 0.49, "thin": 0.10, "shift": 0.5}
                                      # FOUNDERS, the traits of the first loops (neutral: all 0, mid: all 0.5, random: uniform), comes from the variant
MU, STEP = 0.5, 0.25                  # how often a trait changes in a child of kinds one and several, and by how much
TRAIT_PARAMS = dict(traits=True, mu=MU, mut_step=STEP, early_span=14, link_span=6.0)
# the forks that take the difference away, for the kinds one and several: (every loop alive after the shock takes the mean traits of
# the loops alive at the fork tick, from then on children copy their parents exactly)
MECH = {"hom": (True, False), "frz": (False, True), "hfz": (True, True)}


def base_params():
    rec = json.load(open(os.path.join(ROOT, "dev", "frozen_params.json")))
    p = fm.Params(**rec["params"])
    assert (p.geo, p.cascade, p.n_in, p.ambient, p.b, p.birth, p.link_on) == (0.6, 0.10, 3, 12, 0.25, True, True)
    p = p.with_(T=T_RUN, **TRAIT_PARAMS)
    if MOBILE:
        if None in MOVE.values() or None in PAIR:
            raise SystemExit("h2b needs the configuration and the pair of perturbations that part C froze: set MOVE and PAIR in this script first")
        p = p.with_(mobile=True, **MOVE)
    return p


def n_traits():
    return len(fm.trait_names(base_params()))


def founders_for(n0):
    return None if FOUNDERS == "random" else np.full((n_traits(), n0), 0.0 if FOUNDERS == "neutral" else 0.5)


def share(results):
    return {k: float(np.mean(v)) for k, v in results.items() if len(v)}


def special_forks(world, doses, homogenise, freeze, m=None):
    """Like fm.run_forks over every perturbation (none included) at `doses`, with the difference taken away: `homogenise` gives every loop
    alive after the perturbation the mean traits of the loops alive at the fork tick; `freeze` makes children copy their parents exactly
    from the fork on. A replicate has the same random numbers as its twin in the plain battery (the dose is not part of its stream, and
    the draws of the inheritance stream are the same whatever the kind), so a pair differs in the traits alone."""
    m = M if m is None else m
    mean = world.tr.reshape(world.K, -1)[:, world.occ.reshape(-1)].mean(axis=1)
    out = {}
    for kind in PERT:
        res = []
        for j in range(m):
            f = world.fork(kind, j, None if kind == "none" else doses[kind])
            if homogenise:
                flat = f.tr.reshape(f.K, -1)
                for k in range(f.K):
                    flat[k, f.occ.reshape(-1)] = mean[k]
            if freeze:
                f.p = f.p.with_(birth_kind="copy")
            while f.t < f.p.T:
                f.step()
            res.append(bool(f.occ.any()))
        out[kind] = res
    return out


def fork_survivors(world, doses, m):
    """Like fm.run_forks over every perturbation at `doses` (the same forks, the same answers), and for each perturbation the mean moving of the
    loops alive at T (each replicate that has a loop alive counts once), averaged over those replicates (None if none has). For a world that can
    move (h2b); its first value is the one fm.run_forks gives, which selfcheck() confirms."""
    out, moving = {}, {}
    for kind in PERT:
        res, mv = [], []
        for j in range(m):
            f = world.fork(kind, j, None if kind == "none" else doses[kind])
            while f.t < f.p.T:
                f.step()
            res.append(bool(f.occ.any()))
            if f.occ.any():
                mv.append(float(f.tr.reshape(f.K, -1)[f.K - 1, f.occ.reshape(-1)].mean()))
        out[kind] = res
        moving[kind] = float(np.mean(mv)) if mv else None
    return out, moving


def selfcheck(seeds=(700301, 700302, 700303, 700304, 700305, 700306)):
    """What the script's own manipulations must do, on short runs (T = 1,600, fork at 1,000, two replicates, strong mutation): with nothing taken
    away the forks are those of fm.run_forks; for a world of kind copy that starts monomorphic, freezing and homogenising change nothing; and in
    a world of kind one or several a frozen fork brings in no trait value that was not there at the fork tick (every world), while a plain one
    does (at least one world per kind, going through the seeds until one is found). Returns what it saw; stops if a kind has no world to check."""
    saw = {k: [] for k in KINDS}
    p0 = base_params().with_(T=1600, mu=0.5, mut_step=0.25)
    K = n_traits()
    for kind in KINDS:
        p = p0.with_(birth_kind=kind)
        for seed in seeds:
            if kind != "copy" and any("plain brings in" in s and not s.endswith("brings in 0") for s in saw[kind]):
                break
            sub = fm.make_substrate(p, seed)
            w = fm.World(sub, "R", founders=np.zeros((K, p.n0)))
            while w.t < 1000:
                w.step()
            if not w.occ.any():
                continue
            plain = fm.run_forks(w, PERT, 2, doses=CAL)
            if MOBILE:
                assert fork_survivors(w, CAL, 2)[0] == plain, "fork_survivors does not give the forks of fm.run_forks (%s, %d)" % (kind, seed)
            assert special_forks(w, CAL, False, False, m=2) == plain, "special_forks with nothing taken away differs from run_forks (%s, %d)" % (kind, seed)
            if kind == "copy":
                assert special_forks(w, CAL, False, True, m=2) == plain, "freezing changed a world of kind copy"
                assert special_forks(w, CAL, True, False, m=2) == plain, "homogenising changed a monomorphic world"
                saw[kind].append("seed %d: freezing and homogenising change nothing" % seed)
            else:
                before = set(w.tr.reshape(K, -1)[:, w.occ.reshape(-1)].ravel().tolist())
                seen = {}
                for name, freeze in (("plain", False), ("frozen", True)):
                    f = w.fork("none", 0, None)
                    if freeze:
                        f.p = f.p.with_(birth_kind="copy")
                    while f.t < f.p.T:
                        f.step()
                    seen[name] = set(f.tr.reshape(K, -1)[:, f.occ.reshape(-1)].ravel().tolist())
                assert seen["frozen"] <= before, "a frozen fork brought in a trait value that was not there at the fork tick (%s, %d)" % (kind, seed)
                saw[kind].append("seed %d: frozen brings in no new trait value; plain brings in %d" % (seed, len(seen["plain"] - before)))
        assert saw[kind], "the check found no world with a loop alive at the fork tick for kind %s" % kind
        if kind != "copy":
            assert any("plain brings in" in s and not s.endswith("brings in 0") for s in saw[kind]), \
                "no plain fork of kind %s brought in a new trait value, so the check of freezing is empty" % kind
    return saw


def evaluate(seed):
    rows = []
    digests = set()
    for kind in KINDS:
        p = base_params().with_(birth_kind=kind)
        sub = fm.make_substrate(p, seed)
        digests.add(sub.digest)
        w = fm.World(sub, "R", founders=founders_for(p.n0))
        row = dict(kind=kind, seed=seed)
        while w.t < p.T:
            if w.t == FORK_AT:
                row.update(n_at_fork=int(w.occ.sum()), alive_at_fork=bool(w.occ.any()),
                           log_fork=[[float(v) for v in w.tr_log[FORK_AT - 1, k]] for k in range(w.K)])
                if w.occ.any():
                    if MOBILE:
                        cal, row["surv_moving"] = fork_survivors(w, CAL, M)
                    else:
                        cal = fm.run_forks(w, PERT, M, doses=CAL)
                    half = fm.run_forks(w, fm.BATTERY, M, doses=HALF)
                    row.update(cal=share(cal), half=share(half))
                    row["vi_cal"] = fx.viability_index(cal)["vi"]
                    row["vi_half"] = fx.viability_index(dict(half, none=cal["none"]))["vi"]
                    if kind != "copy":                              # copy has no difference to take away
                        for name, (hom, frz) in MECH.items():
                            res = special_forks(w, CAL, hom, frz)
                            row[name] = share(res)
                            row["vi_" + name] = fx.viability_index(res)["vi"]
            w.step()
        s = w.series
        tr = w.tr.reshape(w.K, -1)[:, w.occ.reshape(-1)]
        row.update(alive=bool(s["n_alive"][-1] > 0), lifetime=fx.lifetime(s["n_alive"]), births=int(s["births"].sum()), links=int(s["formed"].sum()),
                   mean_loops=float(s["n_alive"][BURN:].mean()), co_hist=[int(x) for x in w.co_hist],
                   log_end=[[float(v) for v in w.tr_log[-1, k]] for k in range(w.K)], final_traits=tr.tolist())
        rows.append(row)
    assert len(digests) == 1, "the three kinds must share one substrate"
    return rows


def run_all(workers=4, out=OUT):
    t0 = time.time()
    saw = selfcheck()                                           # stops here if the script's own manipulations do not do what they say
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(evaluate, SEEDS, chunksize=1))
    rows = [r for part in parts for r in part]
    meta = {"dev_only": True, "smoke": SMOKE, "kinds": list(KINDS), "seeds": [SEEDS[0], SEEDS[-1], len(SEEDS)], "T": T_RUN, "fork_at": FORK_AT, "m": M,
            "cal": CAL, "half": HALF, "variant": VARIANT, "mobile": MOBILE, "move": MOVE, "pair": list(PAIR), "founders": FOUNDERS, "mu": MU, "step": STEP, "mech": {k: list(v) for k, v in MECH.items()}, "selfcheck": saw,
            "params": base_params().__dict__, "seconds": round(time.time() - t0, 1), "numpy": np.__version__}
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


def line(label, d, predicted=True):
    """Print one paired contrast and return what the reading needs: {v: verdict, mean, p2: two-sided p, n}. v is 'descriptive' when no
    direction was predicted for it."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if len(d) < 2:
        print("    %-58s n=%d" % (label, len(d)))
        return dict(v="not distinguished" if predicted is not None else "descriptive", mean=float("nan"), p2=1.0, n=len(d))
    if predicted is None:                                       # descriptive: no direction was predicted for it
        two = fx.signflip_test(d, "two-sided")
        print("    %-58s n=%-3d %+9.4f (SE %.4f)  two-sided p=%-8.3g (descriptive)" % (label, two["n"], two["mean"], two["se"], two["p"]))
        return dict(v="descriptive", mean=two["mean"], p2=two["p"], n=two["n"])
    one, two, v = verdict(d, predicted)
    print("    %-58s n=%-3d %+9.4f (SE %.4f)  one-sided p=%-8.3g two-sided p=%-8.3g %-18s (80%% power at about %.4f)" % (
        label, one["n"], one["mean"], one["se"], one["p"], two["p"], v, 2.49 * one["se"]))
    return dict(v=v, mean=one["mean"], p2=two["p"], n=one["n"])


MIN_MATCHED = 30                # the size-matched version of H1.1 counts as a check only with at least this many pairs


def read_h1(r11, r14, r14u, r15s, terms, r13):
    """The reading declared in the design note, applied mechanically (the first rule that fits). r11: H1.1; r14, r14u: its size-matched and
    its unconditional versions; r15s: H1.5(b) for the kind several; terms: (a, b), the means of the two terms of the decomposition for several;
    r13: one minus copy (descriptive)."""
    if r11["v"] == "CONTRADICTED":
        return "exact repetition wins (read with the mean traits: a drift to worse values is a load)"
    if r11["v"] == "supported":
        robust = r14["n"] >= MIN_MATCHED and all(r["mean"] > 0 and r["v"] != "CONTRADICTED" for r in (r14, r14u))
        if r15s["v"] == "supported":
            if robust:
                return "difference matters beyond the mean it reaches"
            return "supported, but not robust (the size-matched version has under %d pairs, or one of its two versions lacks the sign or is contradicted)" % MIN_MATCHED
        a, b = terms
        return "search and not insurance" if a >= b else "supported, not resolved between the mean reached and the difference kept"
    if r13["mean"] > 0 and r13["p2"] < 0.05:
        return "a lineage is enough (one minus copy above 0 at two-sided 0.05)"
    return "nothing seen"


def get(by, kind, key, sub=None, where=None):
    out = {}
    for r in by[kind]:
        if where is not None and not where(r):
            continue
        v = r.get(key)
        if v is None:
            continue
        if sub is not None:
            v = v.get(sub)
            if v is None:
                continue
        out[r["seed"]] = v
    return out


def diff(a, b):
    common = sorted(set(a) & set(b))
    return np.array([a[s] - b[s] for s in common], float)


_PRINT = print


def trait_names_of(meta):
    return fm.MOBILE_TRAITS if meta.get("mobile") else fm.TRAITS


def report(path=OUT):
    def print(*a, **k):                                          # noqa: A001  (only the title carries the variant; H1.1 ... H1.5 name the contrasts)
        _PRINT(*[x.replace("Test H1", "Test " + LABEL) if isinstance(x, str) else x for x in a], **k)
    data = json.load(open(path))
    meta, rows = data["meta"], data["rows"]
    by = {k: [r for r in rows if r["kind"] == k] for k in meta["kinds"]}
    print("DEVELOPMENT ONLY. Test H1: the SR-1 setting, arm R, traits on, first loops %s, mu %s, step %s; seeds %d-%d (%d); T = %d; forks at %d, m = %d" % (
        meta["founders"], meta["mu"], meta["step"], meta["seeds"][0], meta["seeds"][1], meta["seeds"][2], meta["T"], meta["fork_at"], meta["m"]))
    print("  calibrated strengths %s; half strengths %s  (%.0f s, numpy %s)" % (meta["cal"], meta["half"], meta["seconds"], meta["numpy"]))
    if meta.get("mobile"):
        print("  mobility on, a third trait (moving): %s; moving 1 was best under %s and moving 0 under %s (part C)" % (meta["move"], meta["pair"][0], meta["pair"][1]))
    print("  the script's own check before the run: %s\n" % meta["selfcheck"])

    print("The runs (means over seeds)")
    print("  %-8s %9s %9s %9s %8s %8s | trait mean at the fork tick (early, linking) | trait variance there" % ("kind", "alive@T", "lifetime", "births", "links", "n@fork"))
    def at_of(rs, i, j):
        v = [r["log_fork"][i][j] for r in rs if np.isfinite(r["log_fork"][i][j])]
        return float(np.mean(v)) if v else float("nan")
    for k in meta["kinds"]:
        rs = by[k]
        nf = [r["n_at_fork"] for r in rs if r["n_at_fork"] > 0]

        def at(i, j):
            return at_of(rs, i, j)
        print("  %-8s %9.3f %9.0f %9.1f %8.1f %8.1f | %.3f, %.3f                         | %.4f, %.4f" % (
            k, np.mean([r["alive"] for r in rs]), np.mean([r["lifetime"] for r in rs]), np.mean([r["births"] for r in rs]),
            np.mean([r["links"] for r in rs]), np.mean(nf) if nf else float("nan"), at(0, 0), at(1, 0), at(0, 1), at(1, 1)))
    if meta.get("mobile"):
        print("  the third trait, moving, at the fork tick (mean, variance; means over seeds): " + "; ".join(
            "%s %.3f, %.4f" % (k, at_of(by[k], 2, 0), at_of(by[k], 2, 1)) for k in meta["kinds"]))
    print("  possible parents at birth (1, 2, 3, 4), all seeds:")
    for k in meta["kinds"]:
        co = np.sum([r["co_hist"] for r in by[k]], axis=0)
        print("    %-8s %s" % (k, " ".join("%d" % x for x in co[1:])))

    print("\nViability (the share of forks that keep a loop alive to T), runs with a loop alive at the fork tick")
    print("  batteries: cal = calibrated strengths; half = half strengths; hom = traits made equal at the fork (the mean); frz = children copy exactly")
    print("  from the fork on; hfz = both. (hom, frz and hfz only for the kinds that have a difference to take away.)")
    print("  %-8s %-9s | %s | %s" % ("kind", "battery", " ".join("%-6s" % k for k in PERT), "vi"))
    for k in meta["kinds"]:
        for bat in ("cal", "half", "hom", "frz", "hfz"):
            rs = [r for r in by[k] if bat in r]
            if not rs:
                continue
            cells = []
            for pk in PERT:
                v = [r[bat][pk] for r in rs if pk in r[bat]]
                cells.append("%-6.3f" % np.mean(v) if v else "%-6s" % "-")
            vi = [r["vi_" + bat] for r in rs]
            print("  %-8s %-9s | %s | %.3f (SE %.3f) n=%d" % (k, bat, " ".join(cells), np.mean(vi), np.std(vi, ddof=1) / np.sqrt(len(vi)), len(vi)))

    def vi(kind, bat="cal"):
        return get(by, kind, "vi_" + bat)

    def prof(kind, pk, bat="cal"):
        return get(by, kind, bat, pk)

    print("\nH1.1  several minus copy, viability index at the calibrated strengths, seeds with a loop alive at the fork tick in both")
    r11 = line("vi (cull, starve, thin, shift)", diff(vi("several"), vi("copy")), True)
    print("H1.2  the gain goes with the shocks: the several-minus-copy contrast in the undisturbed fork is smaller than the shocked one")
    d_none = diff(prof("several", "none"), prof("copy", "none"))
    line("none fork, several minus copy", d_none, None)
    common = sorted(set(vi("several")) & set(vi("copy")) & set(prof("several", "none")) & set(prof("copy", "none")))
    did = np.array([(vi("several")[s] - vi("copy")[s]) - (prof("several", "none")[s] - prof("copy", "none")[s]) for s in common], float)
    r12 = line("(vi contrast) minus (none contrast)", did, True)
    d_half = diff(vi("several", "half"), vi("copy", "half"))
    line("half strengths, several minus copy (graded: between none and calibrated)", d_half, None)
    print("H1.3  one parent with variation against exact copy, and several against one")
    r13 = line("one minus copy, vi", diff(vi("one"), vi("copy")), None)
    line("several minus one, vi", diff(vi("several"), vi("one")), None)
    print("      per perturbation, several minus copy (calibrated):")
    for pk in PERT:
        line("%s" % pk, diff(prof("several", pk), prof("copy", pk)), None)
    print("H1.4  (a) the manipulation: the variance of each trait at the fork tick is larger than in copy (one-sided); the loop counts and the mean traits are descriptive")
    nf = lambda r: r["alive_at_fork"]                            # noqa: E731
    held = []
    for k in ("one", "several"):
        print("      kind %s minus copy:" % k)
        line("loops alive at the fork tick", diff(get(by, k, "n_at_fork", where=nf), get(by, "copy", "n_at_fork", where=nf)), None)
        for i, name in enumerate(trait_names_of(meta)):
            line("mean %s at the fork tick" % name, diff({r["seed"]: r["log_fork"][i][0] for r in by[k] if r["alive_at_fork"]},
                                                          {r["seed"]: r["log_fork"][i][0] for r in by["copy"] if r["alive_at_fork"]}), None)
            held.append(line("variance of %s at the fork tick" % name, diff({r["seed"]: r["log_fork"][i][1] for r in by[k] if r["alive_at_fork"]},
                                                                           {r["seed"]: r["log_fork"][i][1] for r in by["copy"] if r["alive_at_fork"]}),
                             True)["v"] == "supported")
    print("      (b) two other versions of H1.1: loop counts within 3 of each other; every seed, a world with no loop at the fork tick counting 0")
    ns, nc = get(by, "several", "n_at_fork", where=nf), get(by, "copy", "n_at_fork", where=nf)
    close = [s for s in sorted(set(ns) & set(nc)) if abs(ns[s] - nc[s]) <= 3 and s in vi("several") and s in vi("copy")]
    r14 = line("size-matched (loop counts within 3), vi several minus copy", np.array([vi("several")[s] - vi("copy")[s] for s in close]), True)

    def unconditional(kind, bat="cal"):                           # a world with no loop alive at the fork tick has nothing to fork: it counts 0
        return {r["seed"]: (r["vi_" + bat] if ("vi_" + bat) in r else 0.0) for r in by[kind]}
    r14u = line("unconditional (a world with no loop at the fork tick counts 0), vi several minus copy",
                diff(unconditional("several"), unconditional("copy")), True)
    print("      loops alive at the fork tick, over all %d seeds: %s" % (len(by["copy"]), "; ".join(
        "%s %d" % (k, sum(1 for r in by[k] if r["alive_at_fork"])) for k in meta["kinds"])))
    print("H1.5  the gain, taken apart, on the seeds in which the kind and copy both have a loop alive at the fork tick, so that the two terms add up")
    print("      kind minus copy = [the kind with its difference taken away (hfz) minus copy]  (a: the mean it reaches, a search)")
    print("                      + [the kind as it is minus hfz]                              (b: the difference it keeps)")
    r15, terms = {}, {}
    for k in ("one", "several"):
        both = sorted(set(vi(k)) & set(vi("copy")))
        gain = np.array([vi(k)[s] - vi("copy")[s] for s in both], float)
        ta = np.array([vi(k, "hfz")[s] - vi("copy")[s] for s in both], float)
        tb = np.array([vi(k)[s] - vi(k, "hfz")[s] for s in both], float)
        assert np.allclose(gain, ta + tb), "the two terms do not add up to the gain"
        print("    kind %s:" % k)
        line("as it is minus copy (the gain)", gain, None)
        line("(a) hfz minus copy (the mean reached: search)", ta, None)
        r15[k] = line("(b) as it is minus hfz (the difference kept)", tb, True if k == "several" else None)
        terms[k] = (float(ta.mean()) if len(ta) else float("nan"), float(tb.mean()) if len(tb) else float("nan"))
        line("  (b), of which standing: as it is minus hom   [over all seeds with a loop at the fork tick]", diff(vi(k, "cal"), vi(k, "hom")), None)
        line("  (b), of which continuing: as it is minus frz [over all seeds with a loop at the fork tick]", diff(vi(k, "cal"), vi(k, "frz")), None)
        for pk in PERT:
            line("  %s: as it is minus hfz" % pk, diff(prof(k, pk, "cal"), prof(k, pk, "hfz")), None)
    print("\nverdicts: H1.1 %s; H1.2 %s (read only if H1.1 is supported); H1.4(a) %s; H1.4(b) size-matched %s (n=%d), unconditional %s; H1.5(b) several %s" % (
        r11["v"], r12["v"], "held" if held and all(held) else "NOT held (%d of %d variances larger)" % (sum(held), len(held)),
        r14["v"], r14["n"], r14u["v"], r15["several"]["v"]))
    print("terms for several: (a) the mean reached %+.4f, (b) the difference kept %+.4f" % terms["several"])
    print("READING, by the rules declared in the design note: %s" % read_h1(r11, r14, r14u, r15["several"], terms["several"], r13))
    if VARIANT == "h2a":
        print("\nThe predictions declared for H2a in the design note (\"The next stage\"); H2a.1 is the contrast H1.1 above, from the middle")
        at_fork = lambda k, i: {r["seed"]: r["log_fork"][i][0] for r in by[k] if r["alive_at_fork"]}      # noqa: E731
        p22e = line("H2a.2 mean early at the fork tick, several minus copy (predicted above 0)", diff(at_fork("several", 0), at_fork("copy", 0)), True)
        p22l = line("H2a.2 mean linking at the fork tick, copy minus several (predicted above 0)", -diff(at_fork("several", 1), at_fork("copy", 1)), True)
        both = sorted(set(vi("several")) & set(vi("copy")) & set(vi("several", "hfz")))
        ta = np.array([vi("several", "hfz")[s] - vi("copy")[s] for s in both], float)
        tb = np.array([vi("several")[s] - vi("several", "hfz")[s] for s in both], float)
        p23a = line("H2a.3 (a) hfz minus copy, several: the mean reached (predicted above 0)", ta, True)
        p23b = line("H2a.3 (b) as it is minus hfz, several: the difference kept (predicted not distinguished from 0)", tb, None)
        h22 = p22e["v"] == "supported" and p22l["v"] == "supported"
        h23 = p23a["v"] == "supported" and p23b["p2"] >= 0.05
        print("H2a verdicts: H2a.1 %s; H2a.2 %s; H2a.3 %s.   Predicted reading: search and not insurance; the reading found is the one printed above." % (
            r11["v"], "held" if h22 else "NOT held", "held" if h23 else "NOT held"))
    if VARIANT == "h2b":
        print("\nThe predictions declared for H2b in the design note (\"The next stage\"); H2b.1 is the contrast H1.1 above, with three traits")
        p22 = line("H2b.2 standing difference of several: as it is minus hom (predicted above 0)", diff(vi("several", "cal"), vi("several", "hom")), True)
        print("H2b.3 the shocks select: in the forks of several, the mean moving of the loops alive at T minus the mean moving of the loops alive at the fork tick")
        print("      (each fork with a loop alive counts once, each seed once; part C's pair of perturbations: moving 1 best under %s, moving 0 best under %s)" % tuple(meta["pair"]))
        at_fork_mv = {r["seed"]: r["log_fork"][2][0] for r in by["several"] if r["alive_at_fork"]}

        def selected(pk):
            sv = get(by, "several", "surv_moving", pk)
            return np.array([sv[s] - at_fork_mv[s] for s in sorted(set(sv) & set(at_fork_mv))], float)
        p23a = line("H2b.3 under %s, where moving 1 was best (predicted above 0)" % meta["pair"][0], selected(meta["pair"][0]), True)
        p23b = line("H2b.3 under %s, where moving 0 was best (predicted below 0)" % meta["pair"][1], selected(meta["pair"][1]), False)
        print("      the same under every perturbation, for the reader (descriptive; none is the drift with no shock):")
        for pk in PERT:
            line("  %s" % pk, selected(pk), None)
        h23 = p23a["v"] == "supported" and p23b["v"] == "supported"
        print("H2b verdicts: H2b.1 %s; H2b.2 %s; H2b.3 %s (both signs).   Predicted reading: difference matters beyond the mean it reaches; the reading found is the one printed above." % (
            r11["v"], p22["v"], "held" if h23 else "NOT held"))


if __name__ == "__main__":
    if "--report-only" in sys.argv:
        report()
    else:
        m = run_all()
        print("done in %.0f s" % m["seconds"])
        report()
