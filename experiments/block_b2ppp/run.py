#!/usr/bin/env python3
"""Block B2 triple prime: intervention on input uptake and path closure.

Registration: experiments/block_b2ppp/REGISTRATION.md. Loads the B2 prime runner (forms, features) unchanged.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


b2p = load_module("b2p_runner_b2ppp", "experiments/block_b2p/run.py")
bb, wt1, wt2 = b2p.bb, b2p.bb.wt1, b2p.bb.wt2

ALPHA = 0.05 / 9.0
RATIO_MIN = 0.25
CLOSURE_MIN = 0.8
REG = dict(N_TARGET=192, MAX_CAND=400, MIN_REMAINING=31, SEED_B=3920000, PROBE_B=3925000, FORM_SEED=3928000,
           SIGN_SEED=3929000, DRAWS=50000, BOOTS=5000)
SMOKE = dict(N_TARGET=16, MAX_CAND=100, MIN_REMAINING=31, SEED_B=3986000, PROBE_B=3986300, FORM_SEED=3986500,
             SIGN_SEED=3986900, DRAWS=500, BOOTS=200)
CFG = dict(REG)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run_passage(pre, input_zone, target, form, mode):
    """mode: real (the form as input), clamp (each step forced to the input zone), free (no input)."""
    p = copy.deepcopy(pre)
    wt1.forced_step(p, input_zone, target, "normal")
    for sym in form:
        if mode == "real":
            p.step(int(sym))
        elif mode == "clamp":
            wt1.forced_step(p, int(sym), int(sym), "normal")
        else:
            p.step(None)
    ev = p.memory.events[-(len(form) + 1):]
    med = np.array([np.mean([float(e["fluxDelta"]) for e in ev]), np.mean([1.0 - float(e["phaseCoherence"]) for e in ev])])
    return b2p.state_feats(p), med


def run():
    b2p.CFG.update(FORM_SEED=CFG["FORM_SEED"])
    valid, partial, scr, edges = b2p.make_forms()
    flat_scr = [f for s in scr for f in s]
    flat_par = [f for s in partial for f in s]
    allforms = valid + flat_par + flat_scr
    fam = np.array(list(range(b2p.N_VALID)) + [i // b2p.N_PARTIAL for i in range(len(flat_par))]
                   + [i // b2p.N_SCR for i in range(len(flat_scr))])
    is_valid = np.array([1] * len(valid) + [0] * len(flat_par) + [0] * len(flat_scr), dtype=bool)
    is_scr = np.array([0] * len(valid) + [0] * len(flat_par) + [1] * len(flat_scr), dtype=bool)
    bb.CFG.update(N_TARGET=CFG["N_TARGET"], MAX_CAND=CFG["MAX_CAND"], MIN_REMAINING=CFG["MIN_REMAINING"],
                  SEED_B=CFG["SEED_B"], PROBE_B=CFG["PROBE_B"])
    lins, tried = bb.build_lineages(valid, flat_scr + flat_par)
    n = len(lins)
    DA, DB, DC, DRES = [], [], [], []
    for L in lins:
        pre, e, inputs = L["e"]["pre"], L["e"], L["inputs"]
        FA, MA, FB, FC = [], [], [], []
        for f in allforms:
            fa, ma = run_passage(pre, inputs[0], e["target"], f, "real")
            fb, _ = run_passage(pre, inputs[0], e["target"], f, "clamp")
            fc, _ = run_passage(pre, inputs[0], e["target"], f, "free")
            FA.append(fa); MA.append(ma); FB.append(fb); FC.append(fc)
        FA, MA, FB, FC = np.array(FA), np.array(MA), np.array(FB), np.array(FC)
        dA = FA[is_valid].mean(axis=0) - FA[is_scr].mean(axis=0)
        DA.append(dA)
        DB.append(FB[is_valid].mean(axis=0) - FB[is_scr].mean(axis=0))
        DC.append(FC[is_valid].mean(axis=0) - FC[is_scr].mean(axis=0))
        Fc, Mc = FA.copy(), MA.copy()
        for q in range(b2p.N_VALID):
            Fc[fam == q] -= FA[fam == q].mean(axis=0)
            Mc[fam == q] -= MA[fam == q].mean(axis=0)
        B, *_ = np.linalg.lstsq(Mc, Fc, rcond=None)
        dM = MA[is_valid].mean(axis=0) - MA[is_scr].mean(axis=0)
        DRES.append(dA - dM @ B)
    DA, DB, DC, DRES = map(np.array, (DA, DB, DC, DRES))
    rng = np.random.default_rng(CFG["SIGN_SEED"])
    signs = rng.choice([-1.0, 1.0], size=(CFG["DRAWS"], n))
    idx = rng.integers(0, n, size=(CFG["BOOTS"], n))

    def sf_one(x):
        m = x.mean()
        return (1 + int((((signs @ x) / n) >= m - 1e-15).sum())) / (1 + CFG["DRAWS"])

    res = {"test": "B2triplePrime", "n_lineages": n, "tried": tried, "alpha": ALPHA, "features": {}}
    machinery = bool(np.all(np.abs(DC) < 1e-12))
    h2, h3 = [], []
    for j, k in enumerate(b2p.STATE_KEYS):
        a, b, r = DA[:, j], DB[:, j], DRES[:, j]
        ratio = b[idx].mean(axis=1) / np.where(np.abs(a[idx].mean(axis=1)) > 1e-15, a[idx].mean(axis=1), np.nan)
        rlo, rhi = np.nanpercentile(ratio, [2.5, 97.5])
        att = 1.0 - r[idx].mean(axis=1) / np.where(np.abs(a[idx].mean(axis=1)) > 1e-15, a[idx].mean(axis=1), np.nan)
        alo, ahi = np.nanpercentile(att, [2.5, 97.5])
        pB = sf_one(b)
        res["features"][k] = {"real_contrast": float(a.mean()), "clamped_full_uptake_contrast": float(b.mean()),
                              "clamped_p_one_sided": pB, "clamped_over_real_ci95": [float(rlo), float(rhi)],
                              "clamped_over_real_point": float(b.mean() / a.mean()) if abs(a.mean()) > 1e-15 else None,
                              "path_adjusted_contrast": float(r.mean()), "closure_ci95": [float(alo), float(ahi)],
                              "free_contrast_max_abs": float(np.abs(DC[:, j]).max())}
        if k in ("strain_mass", "hysteresis"):
            h2.append(b.mean() > 0 and pB <= ALPHA and rlo > RATIO_MIN)
            h3.append(alo > CLOSURE_MIN)
    H2, H3 = all(h2), all(h3)
    if not machinery:
        verdict = "INVALID_MACHINERY"
    elif H2 and H3:
        verdict = "UPTAKE_NOT_SOLE_PATH_CLOSED"
    elif (not H2) and H3:
        verdict = "UPTAKE_SUFFICIENT_PATH_CLOSED"
    elif H2 and not H3:
        verdict = "UPTAKE_NOT_SOLE_PATH_OPEN"
    else:
        verdict = "INDETERMINATE"
    res.update({"machinery_free_contrast_zero": machinery, "H2_effect_persists_under_full_uptake": H2,
                "H3_path_descriptors_close_the_effect": H3, "verdict": verdict})
    return res


def report(res, path):
    L = ["# B2 triple prime result", "", "- verdict: **{}** (alpha {:.5f})".format(res["verdict"], res["alpha"]),
         "- lineages {}; machinery (no-input contrast exactly zero): {}".format(res["n_lineages"], res["machinery_free_contrast_zero"]),
         "- effect persists under full-uptake clamp (both features): {}; path descriptors close the effect: {}".format(
             res["H2_effect_persists_under_full_uptake"], res["H3_path_descriptors_close_the_effect"]), ""]
    for k, v in res["features"].items():
        L.append("- {}: real {:+.5f}; clamped full uptake {:+.5f} (p {:.4g}; ratio {} CI {:.2f} to {:.2f}); path-adjusted {:+.5f} (closure CI {:.2f} to {:.2f})".format(
            k, v["real_contrast"], v["clamped_full_uptake_contrast"], v["clamped_p_one_sided"],
            "n/a" if v["clamped_over_real_point"] is None else "{:.2f}".format(v["clamped_over_real_point"]),
            v["clamped_over_real_ci95"][0], v["clamped_over_real_ci95"][1], v["path_adjusted_contrast"],
            v["closure_ci95"][0], v["closure_ci95"][1]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="experiments/block_b2ppp/results")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        CFG.update(SMOKE)
    for rel, expected in b2p.FROZEN.items():
        if sha256_file(os.path.join(ROOT, rel)) != expected:
            raise SystemExit("frozen hash mismatch: " + rel)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    res = run()
    reg = os.path.join(ROOT, "experiments/block_b2ppp/REGISTRATION.md")
    res["meta"] = {"smoke": a.smoke, "runner_sha256": sha256_file(os.path.abspath(__file__)),
                   "b2p_runner_sha256": sha256_file(os.path.join(ROOT, "experiments/block_b2p/run.py")),
                   "registration_sha256": sha256_file(reg) if os.path.exists(reg) else None,
                   "python": sys.version.split()[0], "numpy": np.__version__}
    with open(os.path.join(out, "B2TRIPLEPRIME.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, sort_keys=True)
    report(res, os.path.join(out, "REPORT.md"))
    print(json.dumps({"verdict": res["verdict"], "n": res["n_lineages"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
