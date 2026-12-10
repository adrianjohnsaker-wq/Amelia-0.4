#!/usr/bin/env python3
"""Block G1: germination in the metastable regime of the Python substrate.

Registered in REGISTRATION.md.  Deterministic substrate: all variation is in the phase
vector (seed) and in the intervention.  Absorbing set {3,6}; T = first-passage step.
"""
import argparse, copy, itertools, json, math, os, random, sys, time
from math import comb
import numpy as np
from scipy.stats import skew, kurtosis

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments", "p316"))
from DynamicNumogram import DynamicNumogramProcess  # noqa: E402
from FullNumogram import FULL_NUMOGRAM_GATES as GATES  # noqa: E402

OUT = {}
for g in GATES:
    OUT.setdefault(int(g["source"]), set()).add(int(g["target"]))

LIN_BASE = 3930000
SF_SEED = 3939000
BOOT_SEED = 3938000
N_TARGET = 192
MAX_DRAWS = 1000
H = 1500
ONSETS = (10, 16, 22, 28, 34, 40, 46)
DOSES = (1, 2, 3, 4, 6, 8)
LARGE = 50
T0_MIN, T0_MAX = 80, 1400
ALPHA = 0.05 / 11
TRAP = (3, 6)


def phases(seed):
    r = random.Random(seed)
    return [r.uniform(0, 2 * math.pi) for _ in range(10)]


def run_to_absorb(p, limit=H):
    """Continue free running until entering the trap or reaching limit steps; return T (step index of entry) or H."""
    while p.step_count < limit:
        z = int(p.step(None)["to_zone"])
        if z in TRAP:
            return p.step_count - 1
    return H


def baseline(ph):
    p = DynamicNumogramProcess(phase_permutation=ph, current_zone=0)
    return run_to_absorb(p)


def snapshots(ph):
    """Free-run baseline; return T0 and deep-copied processes taken after ONSET steps."""
    p = DynamicNumogramProcess(phase_permutation=ph, current_zone=0)
    snaps = {}
    for t in range(1, max(ONSETS) + 1):
        z = int(p.step(None)["to_zone"])
        if t in ONSETS:
            snaps[t] = copy.deepcopy(p)
        if z in TRAP:
            return None, None
    T0 = run_to_absorb(p)
    return T0, snaps


def germ(p, dose, mode):
    """Apply `dose` inputs; mode 'deflect': lowest-numbered open target other than the natural choice;
    mode 'reinforce': the natural choice. Returns number of followed deflections and first-step followed flag."""
    followed = []
    for _ in range(dose):
        nat = int(copy.deepcopy(p).step(None)["to_zone"])
        if mode == "reinforce":
            to = int(p.step(nat)["to_zone"])
            followed.append(None)
            continue
        alts = sorted(z for z in OUT[p.current_zone] if z != nat)
        if not alts:
            to = int(p.step(None)["to_zone"])
            followed.append(None)
        else:
            a = alts[0]
            to = int(p.step(a)["to_zone"])
            followed.append(to == a)
        if to in TRAP:
            break
    return followed


def trial(snap, dose, mode):
    p = copy.deepcopy(snap)
    fl = germ(p, dose, mode)
    if int(p.current_zone) in TRAP:
        return p.step_count - 1, fl
    return run_to_absorb(p), fl


def lineage_record(seed):
    ph = phases(seed)
    T0, snaps = snapshots(ph)
    if T0 is None or not (T0_MIN <= T0 <= T0_MAX):
        return {"seed": seed, "pass": False, "T0": T0}
    units = []
    machinery_ok = True
    for t0 in ONSETS:
        rec = {"onset": t0, "dT": {}, "followed1": None}
        for d in DOSES:
            T, fl = trial(snaps[t0], d, "deflect")
            rec["dT"][d] = T - T0
            if d == 1:
                rec["followed1"] = fl[0]
        # reinforce control: must be identical to baseline
        for d in (1, 8):
            Tr, _ = trial(snaps[t0], d, "reinforce")
            if Tr != T0:
                machinery_ok = False
        units.append(rec)
    return {"seed": seed, "pass": True, "T0": T0, "units": units, "machinery_ok": machinery_ok}


def sign_flip_p(x, n=50000, seed=SF_SEED):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    obs = x.mean()
    cnt = 0
    for _ in range(n // 5000):
        s = rng.choice([-1.0, 1.0], size=(5000, len(x)))
        cnt += int(((s * x).mean(axis=1) >= obs - 1e-15).sum())
    return (1 + cnt) / (1 + (n // 5000) * 5000), obs


def bc(x):
    x = np.asarray(x, float)
    n = len(x)
    g = skew(x, bias=False)
    k = kurtosis(x, fisher=True, bias=False)
    return float((g * g + 1) / (k + 3 * (n - 1) ** 2 / ((n - 2) * (n - 3))))


def unit_excess(dts):
    large = [int(abs(dts[d]) >= LARGE) for d in DOSES]
    m = sum(large)
    mono = int(all(large[i] <= large[i + 1] for i in range(len(large) - 1)))
    null = 1.0 / comb(len(DOSES), m)
    return mono, null, m, large


def analyse(recs):
    n = len(recs)
    mach = all(r["machinery_ok"] for r in recs)
    ex_l, mono_inf, null_inf, d1 = [], [], [], {}
    d1_by_lin = []
    prop_large = {d: [] for d in DOSES}
    interm_share = []
    elig_rate = []
    for r in recs:
        es, el = [], 0
        d1l = []
        for u in r["units"]:
            fol = u["followed1"]
            if fol is not True:
                continue
            el += 1
            mono, null, m, large = unit_excess({int(k): v for k, v in u["dT"].items()})
            es.append(mono - null)
            if 0 < m < len(DOSES):
                mono_inf.append(mono)
                null_inf.append(null)
            for d, lg in zip(DOSES, large):
                prop_large[d].append(lg)
            d1l.append(abs(u["dT"][1] if 1 in u["dT"] else u["dT"]["1"]))
        elig_rate.append(el / len(r["units"]))
        d1_by_lin.append(d1l)
        ex_l.append(float(np.mean(es)) if len(es) >= 3 else None)
    keep = [i for i, v in enumerate(ex_l) if v is not None]
    exv = np.array([ex_l[i] for i in keep])
    p1, obs1 = sign_flip_p(exv)
    # BC on log1p|dT| at dose 1, bootstrap over lineages
    rng = np.random.default_rng(BOOT_SEED)
    pooled = np.log1p(np.concatenate([np.array(d1_by_lin[i], float) for i in keep if d1_by_lin[i]]))
    bc_obs = bc(pooled)
    boots = []
    lin_arr = [np.log1p(np.array(d1_by_lin[i], float)) for i in keep if d1_by_lin[i]]
    for _ in range(10000):
        idx = rng.integers(0, len(lin_arr), len(lin_arr))
        boots.append(bc(np.concatenate([lin_arr[j] for j in idx])))
    lo = float(np.percentile(boots, 100 * ALPHA))
    raw1 = np.concatenate([np.array(d1_by_lin[i], float) for i in keep if d1_by_lin[i]])
    classes = {
        "heal": float((raw1 == 0).mean()),
        "small_1_49": float(((raw1 > 0) & (raw1 < LARGE)).mean()),
        "large_50plus": float((raw1 >= LARGE).mean()),
    }
    g1 = (p1 <= ALPHA) and obs1 > 0
    g2 = lo > 0.555
    if not mach:
        verdict = "INVALID_MACHINERY"
    elif g1 and g2:
        verdict = "GERMINATION_UNIT_THRESHOLD_ALL_OR_NONE"
    elif g1:
        verdict = "UNIT_THRESHOLD_ONLY"
    elif g2:
        verdict = "ALL_OR_NONE_ONLY"
    else:
        verdict = "INDETERMINATE"
    curve = {d: float(np.mean(v)) for d, v in prop_large.items()}
    # large-effect descriptives
    gains = []
    for r in recs:
        for u in r["units"]:
            if u["followed1"] is True:
                v = abs(u["dT"][1] if 1 in u["dT"] else u["dT"]["1"])
                if v >= LARGE:
                    gains.append(v)
    return {
        "verdict": verdict, "alpha": ALPHA, "n_lineages": n, "n_lineages_used": len(keep),
        "machinery_ok": mach,
        "G1_mean_excess_monotone": obs1, "G1_p": p1,
        "G1_informative_units": len(mono_inf),
        "G1_informative_monotone_fraction": float(np.mean(mono_inf)) if mono_inf else None,
        "G1_informative_null_fraction": float(np.mean(null_inf)) if null_inf else None,
        "G2_bc_log1p_dose1": bc_obs, "G2_bc_lower_bound": lo,
        "dose1_class_shares": classes,
        "population_curve_P_large_by_dose": curve,
        "uptake_dose1_rate_mean": float(np.mean(elig_rate)),
        "dose1_large_effect_median_abs_dT": float(np.median(gains)) if gains else None,
        "n_large_dose1": len(gains),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", type=int, default=LIN_BASE)
    ap.add_argument("--n", type=int, default=N_TARGET)
    ap.add_argument("--maxdraw", type=int, default=MAX_DRAWS)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    recs, draws, fails = [], 0, 0
    while len(recs) < a.n and draws < a.maxdraw:
        r = lineage_record(a.base + draws)
        draws += 1
        if r["pass"]:
            recs.append(r)
        else:
            fails += 1
    res = {"draws": draws, "screen_fail": fails, "screen_pass": len(recs)}
    if len(recs) < a.n:
        res["verdict"] = "REGIME_ABSENT"
        res["analysis"] = None
    else:
        res["analysis"] = analyse(recs)
        res["verdict"] = res["analysis"]["verdict"]
    p = DynamicNumogramProcess(current_zone=0)
    res["canonical_T0"] = run_to_absorb(p)
    res["elapsed_s"] = round(time.time() - t0, 1)
    with open(os.path.join(a.out, "G1.json"), "w") as f:
        json.dump({"result": res, "records": recs}, f)
    with open(os.path.join(a.out, "REPORT.md"), "w") as f:
        f.write("# Block G1 report\n\n```json\n" + json.dumps(res, indent=2) + "\n```\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
