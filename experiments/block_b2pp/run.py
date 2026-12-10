#!/usr/bin/env python3
"""Block B2 double prime: input-uptake mediation of the order effect on ProcessFieldMemory state.

Registration: experiments/block_b2pp/REGISTRATION.md. Loads the B2 prime runner (forms, features) unchanged.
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


b2p = load_module("b2p_runner_b2pp", "experiments/block_b2p/run.py")
bb, wt1, wt2 = b2p.bb, b2p.bb.wt1, b2p.bb.wt2

ALPHA = 0.05 / 8.0
ATT_MIN = 0.5
REG = dict(N_TARGET=192, MAX_CAND=400, MIN_REMAINING=31, SEED_B=3930000, PROBE_B=3935000, FORM_SEED=3938000,
           SIGN_SEED=3939000, DRAWS=50000, BOOTS=5000)
SMOKE = dict(N_TARGET=16, MAX_CAND=100, MIN_REMAINING=31, SEED_B=3987000, PROBE_B=3987300, FORM_SEED=3987500,
             SIGN_SEED=3987900, DRAWS=500, BOOTS=200)
CFG = dict(REG)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def passage_uptake(pre, input_zone, target, form):
    """passage_real with logging: how many of the form's inputs the substrate followed."""
    p = copy.deepcopy(pre)
    wt1.forced_step(p, input_zone, target, "normal")
    followed = reachable = 0
    for sym in form:
        src = int(p.current_zone)
        tg = {int(g["target"]) for g in p.gates if bool(g["isOpen"]) and int(g["source"]) == src}
        reachable += int(int(sym) in tg)
        out = p.step(int(sym))
        followed += int(int(out["to_zone"]) == int(sym))
    return p, followed, reachable


def boot_ci(x, rng, boots):
    n = len(x)
    idx = rng.integers(0, n, size=(boots, n))
    return idx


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
    D, Dres, slopes, dU, selfcheck = [], [], [], [], True
    for li, L in enumerate(lins):
        pre, e, inputs = L["e"]["pre"], L["e"], L["inputs"]
        F, U = [], []
        for fi, f in enumerate(allforms):
            p, fol, _ = passage_uptake(pre, inputs[0], e["target"], f)
            F.append(b2p.state_feats(p))
            U.append(fol)
            if li == 0 and fi < 3:
                q = wt2.passage_real(pre, inputs[0], e["target"], f)[0]
                selfcheck = selfcheck and bool(np.allclose(b2p.state_feats(q), b2p.state_feats(p)))
        F, U = np.array(F), np.array(U, dtype=float)
        Fc, Uc = F.copy(), U.copy()
        for q in range(b2p.N_VALID):
            Fc[fam == q] -= F[fam == q].mean(axis=0)
            Uc[fam == q] -= U[fam == q].mean()
        denom = float((Uc ** 2).sum())
        b = (Uc @ Fc) / denom if denom > 1e-12 else np.zeros(F.shape[1])
        d = F[is_valid].mean(axis=0) - F[is_scr].mean(axis=0)
        du = float(U[is_valid].mean() - U[is_scr].mean())
        D.append(d)
        dU.append(du)
        slopes.append(b)
        Dres.append(d - b * du)
    D, Dres, slopes, dU = np.array(D), np.array(Dres), np.array(slopes), np.array(dU)
    rng = np.random.default_rng(CFG["SIGN_SEED"])
    signs = rng.choice([-1.0, 1.0], size=(CFG["DRAWS"], n))

    def sf_p(x, two=True):
        m = x.mean()
        sim = (signs @ x) / n
        return (1 + int(((np.abs(sim) >= abs(m) - 1e-15) if two else (sim >= m - 1e-15)).sum())) / (1 + CFG["DRAWS"])

    idx = rng.integers(0, n, size=(CFG["BOOTS"], n))
    out = {"uptake_valid_minus_scrambled": {"mean": float(dU.mean()), "p_one_sided": sf_p(dU, two=False)},
           "features": {}}
    ok_slope, ok_att = [], []
    for j, k in enumerate(b2p.STATE_KEYS):
        raw, res = D[:, j], Dres[:, j]
        att = 1.0 - res[idx].mean(axis=1) / np.where(np.abs(raw[idx].mean(axis=1)) > 1e-15, raw[idx].mean(axis=1), np.nan)
        lo, hi = np.nanpercentile(att, [2.5, 97.5])
        out["features"][k] = {"raw_contrast_mean": float(raw.mean()), "adjusted_contrast_mean": float(res.mean()),
                              "uptake_slope_mean": float(slopes[:, j].mean()), "uptake_slope_p": sf_p(slopes[:, j]),
                              "attenuation_ci95": [float(lo), float(hi)], "attenuation_point": float(1 - res.mean() / raw.mean()) if abs(raw.mean()) > 1e-15 else None}
        if k in ("strain_mass", "hysteresis"):
            ok_slope.append(slopes[:, j].mean() > 0 and out["features"][k]["uptake_slope_p"] <= ALPHA)
            ok_att.append(lo > ATT_MIN)
    uptake_ok = dU.mean() > 0 and out["uptake_valid_minus_scrambled"]["p_one_sided"] <= ALPHA
    if uptake_ok and all(ok_slope) and all(ok_att):
        verdict = "MEDIATED"
    elif uptake_ok and all(ok_slope):
        verdict = "PARTIALLY_MEDIATED"
    else:
        verdict = "NOT_MEDIATED"
    out.update({"test": "B2doubleprime", "n_lineages": n, "tried": tried, "alpha": ALPHA, "verdict": verdict,
                "selfcheck_replay_identical": selfcheck})
    return out


def report(res, path):
    L = ["# B2 double prime result", "", "- verdict: **{}** (alpha {:.5f})".format(res["verdict"], res["alpha"]),
         "- lineages {}; replay self-check identical to passage_real: {}".format(res["n_lineages"], res["selfcheck_replay_identical"]),
         "- followed inputs, valid minus scrambled: mean {:+.3f}, one-sided p {:.4g}".format(
             res["uptake_valid_minus_scrambled"]["mean"], res["uptake_valid_minus_scrambled"]["p_one_sided"]), ""]
    for k, v in res["features"].items():
        L.append("- {}: raw contrast {:+.5f}; uptake-adjusted {:+.5f}; uptake slope {:+.5f} (p {:.4g}); attenuation {} (95% CI {:.2f} to {:.2f})".format(
            k, v["raw_contrast_mean"], v["adjusted_contrast_mean"], v["uptake_slope_mean"], v["uptake_slope_p"],
            "n/a" if v["attenuation_point"] is None else "{:.2f}".format(v["attenuation_point"]), v["attenuation_ci95"][0], v["attenuation_ci95"][1]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="experiments/block_b2pp/results")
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
    reg = os.path.join(ROOT, "experiments/block_b2pp/REGISTRATION.md")
    res["meta"] = {"smoke": a.smoke, "runner_sha256": sha256_file(os.path.abspath(__file__)),
                   "b2p_runner_sha256": sha256_file(os.path.join(ROOT, "experiments/block_b2p/run.py")),
                   "registration_sha256": sha256_file(reg) if os.path.exists(reg) else None,
                   "python": sys.version.split()[0], "numpy": np.__version__}
    with open(os.path.join(out, "B2DOUBLEPRIME.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, sort_keys=True)
    report(res, os.path.join(out, "REPORT.md"))
    print(json.dumps({"verdict": res["verdict"], "n": res["n_lineages"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
