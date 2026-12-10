#!/usr/bin/env python3
"""Block B2 prime: state-level test of diagrammatic (gate-validity) efficacy.

Prospective follow-up to B2 and to the exploratory audit in experiments/audit/. Registration:
experiments/block_b2p/REGISTRATION.md. Reuses the frozen runners and the Block B lineage builder unchanged.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import statistics
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
for _p in (ROOT, os.path.join(ROOT, "experiments", "p316")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


bb = load_module("block_b_runner_b2p", "experiments/block_b/run.py")
wt2 = bb.wt2
KEYS = bb.KEYS

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
    "experiments/warp_t1/run.py": "e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819",
    "experiments/warp_t2/run.py": "39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd",
}
STATE_KEYS = ["strain_mass", "hysteresis", "bias_mag", "strain_hhi"]
ALPHA = 0.05 / 7.0
DZ_MIN = 0.25
N_VALID, N_PARTIAL, N_SCR = 12, 2, 4
FORM_LEN = 8

REG = dict(N_TARGET=192, MAX_CAND=400, MIN_REMAINING=31, SEED_B=3940000, PROBE_B=3945000, FORM_SEED=3950000,
           SIGN_SEED=3952000, DRAWS=50000, BEH_DRAWS=20000)
SMOKE = dict(N_TARGET=8, MAX_CAND=60, MIN_REMAINING=31, SEED_B=3989000, PROBE_B=3989300, FORM_SEED=3989500,
             SIGN_SEED=3989600, DRAWS=500, BEH_DRAWS=200)
CFG = dict(REG)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)


def gate_pairs(w, edges):
    return sum(1 for a, b in zip(w, w[1:]) if a != b and (a, b) in edges)


def make_forms():
    edges = bb.edge_set(bb.p317.clone_gates()) if hasattr(bb, "edge_set") else None
    if edges is None:
        from DynamicNumogram import edge_set
        edges = edge_set(bb.p317.clone_gates())
    valid, partial, scr = [], [], []
    k = attempt = 0
    while len(valid) < N_VALID:
        rng = random.Random(CFG["FORM_SEED"] + 1000 * k + attempt)
        attempt += 1
        start = rng.choice(sorted({s for (s, t) in edges if s != t}))
        walk = bb.gate_walk(rng, start, edges, FORM_LEN)
        if len(set(walk)) < 5 or any(sorted(walk) == sorted(w) for w in valid):
            continue
        valid.append(walk)
        k += 1
    used = [list(w) for w in valid]
    for k, walk in enumerate(valid):
        s_list, p_list = [], []
        for kind, target, store, lo, hi, moved_min in (("partial", N_PARTIAL, p_list, 3, 5, 4), ("scr", N_SCR, s_list, 0, 2, 6)):
            attempt = 0
            while len(store) < target:
                attempt += 1
                if attempt > 200000:
                    raise RuntimeError("no {} form for {}".format(kind, k))
                rng = random.Random(CFG["FORM_SEED"] + (300000 if kind == "partial" else 500000) + 1000 * k + attempt)
                cand = walk[:]
                rng.shuffle(cand)
                moved = sum(1 for a, b in zip(cand, walk) if a != b)
                gp = gate_pairs(cand, edges)
                if moved >= moved_min and lo <= gp <= hi and cand not in used:
                    store.append(cand)
                    used.append(cand)
        partial.append(p_list)
        scr.append(s_list)
    return valid, partial, scr, edges


def state_feats(p):
    r = p.memory.read_memory_bias()
    st = np.array(list(map(float, p.memory.zone_strain_history)))
    return np.array([st.sum(), float(r.hysteresis_tension), float(np.mean(np.abs(np.array(list(map(float, r.bias_vector)))))),
                     float(((st / st.sum()) ** 2).sum()) if st.sum() else 0.0])


def mv_state(D, seed, draws):
    """Paired multivariate sign-flip over the state features. D: lineages x features (paired differences)."""
    n = D.shape[0]
    sd = D.std(axis=0, ddof=1)
    ok = sd > 1e-12
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(draws, n))
    obs = float((((D.mean(axis=0)[ok]) / sd[ok]) ** 2).sum())
    sim = ((signs @ D[:, ok]) / n / sd[ok]) ** 2
    ge = int((sim.sum(axis=1) >= obs - 1e-12).sum())
    p_mv = (1 + ge) / (1 + draws)
    comps, raw = {}, {}
    for j, k in enumerate(STATE_KEYS):
        if not ok[j]:
            comps[k] = {"mean": 0.0, "d_z": 0.0, "p_two_sided": 1.0}
            raw[k] = 1.0
            continue
        sim_j = np.abs((signs @ D[:, j]) / n)
        p = (1 + int((sim_j >= abs(D[:, j].mean()) - 1e-15).sum())) / (1 + draws)
        comps[k] = {"mean": float(D[:, j].mean()), "d_z": float(D[:, j].mean() / sd[j]), "p_two_sided": p}
        raw[k] = p
    order = sorted(raw.items(), key=lambda kv: (kv[1], kv[0]))
    run, m = 0.0, len(order)
    for i, (k, p) in enumerate(order):
        run = max(run, min(1.0, (m - i) * p))
        comps[k]["holm_p"] = run
    return {"p": p_mv, "components": comps}


def spearman(x, y):
    from scipy.stats import rankdata
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() < 1e-12 or ry.std() < 1e-12:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def run():
    valid, partial, scr, edges = make_forms()
    flat_scr = [f for s in scr for f in s]
    flat_par = [f for s in partial for f in s]
    bb.CFG.update(N_TARGET=CFG["N_TARGET"], MAX_CAND=CFG["MAX_CAND"], MIN_REMAINING=CFG["MIN_REMAINING"], SEED_B=CFG["SEED_B"],
                  PROBE_B=CFG["PROBE_B"])
    lins, tried = bb.build_lineages(valid, flat_scr + flat_par)
    n = len(lins)
    gp_valid = [gate_pairs(f, edges) for f in valid]
    gp_par = [gate_pairs(f, edges) for f in flat_par]
    gp_scr = [gate_pairs(f, edges) for f in flat_scr]
    D_main, D_null, RHO, BEH_V, BEH_S = [], [], [], [], []
    for L in lins:
        pre, e, inputs, seed, probe = L["e"]["pre"], L["e"], L["inputs"], L["seed"], L["probe"]
        fv, fp, fs = [], [], []
        for f in valid:
            fv.append(state_feats(wt2.passage_real(pre, inputs[0], e["target"], f)[0]))
        for f in flat_par:
            fp.append(state_feats(wt2.passage_real(pre, inputs[0], e["target"], f)[0]))
        for f in flat_scr:
            fs.append(state_feats(wt2.passage_real(pre, inputs[0], e["target"], f)[0]))
        fv, fp, fs = np.array(fv), np.array(fp), np.array(fs)
        D_main.append(fv.mean(axis=0) - fs.mean(axis=0))
        A = np.array([fs[k * N_SCR + j] for k in range(N_VALID) for j in range(N_SCR // 2)])
        B = np.array([fs[k * N_SCR + j] for k in range(N_VALID) for j in range(N_SCR // 2, N_SCR)])
        D_null.append(A.mean(axis=0) - B.mean(axis=0))
        allf = np.concatenate([fv, fp, fs])
        allg = np.array(gp_valid + gp_par + gp_scr, dtype=float)
        fam = np.array(list(range(N_VALID)) + [i // N_PARTIAL for i in range(len(flat_par))] + [i // N_SCR for i in range(len(flat_scr))])
        cen = allf.copy()
        for q in range(N_VALID):
            cen[fam == q] -= allf[fam == q].mean(axis=0)
        RHO.append([spearman(allg, cen[:, j]) for j in range(len(STATE_KEYS))])
        rv, rs = [], []
        for f in valid:
            p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
            rv.append(bb.vec(bb.release(pre, p.memory, p.deformation_tensor, seed, probe)))
        for f in flat_scr:
            p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
            rs.append(bb.vec(bb.release(pre, p.memory, p.deformation_tensor, seed, probe)))
        BEH_V.append(np.mean(rv, axis=0))
        BEH_S.append(np.mean(rs, axis=0))
    D_main, D_null, RHO = np.array(D_main), np.array(D_null), np.array(RHO)
    mv_main = mv_state(D_main, CFG["SIGN_SEED"], CFG["DRAWS"])
    mv_null = mv_state(D_null, CFG["SIGN_SEED"] + 1, CFG["DRAWS"])
    surv = [k for k, v in mv_main["components"].items() if v["holm_p"] <= 0.05]
    primary_dir = [k for k in surv if k in ("strain_mass", "hysteresis") and mv_main["components"][k]["mean"] > 0
                   and mv_main["components"][k]["d_z"] >= DZ_MIN]
    primary_ok = mv_main["p"] <= ALPHA and bool(primary_dir)
    null_ok = mv_null["p"] > 0.05
    dose = {}
    rng = np.random.default_rng(CFG["SIGN_SEED"] + 2)
    signs = rng.choice([-1.0, 1.0], size=(CFG["DRAWS"], n))
    for j, k in enumerate(STATE_KEYS):
        r = RHO[:, j]
        sim = np.abs((signs @ r) / n)
        dose[k] = {"mean_rho": float(r.mean()), "p_two_sided": (1 + int((sim >= abs(r.mean()) - 1e-15).sum())) / (1 + CFG["DRAWS"])}
    wt2.DRAWS = CFG["BEH_DRAWS"]
    beh = wt2.multivar([dict(zip(KEYS, v)) for v in BEH_V], [dict(zip(KEYS, v)) for v in BEH_S], CFG["SIGN_SEED"] + 10, CFG["SIGN_SEED"] + 20)
    if primary_ok and null_ok:
        verdict = "PASS"
    elif primary_ok:
        verdict = "NOT_VALIDITY_SPECIFIC"
    else:
        verdict = "FAIL"
    return {"test": "B2prime", "n_lineages": n, "tried": tried, "alpha": ALPHA, "verdict": verdict,
            "primary": mv_main, "primary_direction_replicating_components": primary_dir, "primary_ok": primary_ok,
            "null_contrast": mv_null, "null_contrast_ok": null_ok, "dose_response_descriptive": dose,
            "gate_pairs": {"valid": gp_valid, "partial_range": [min(gp_par), max(gp_par)], "scrambled_range": [min(gp_scr), max(gp_scr)]},
            "behavioural_late_release_descriptive": {"p": beh["p"], "components": beh["components"]}}


def report(res, path):
    L = ["# B2 prime result", "", "- verdict: **{}** (alpha {:.5f})".format(res["verdict"], res["alpha"]),
         "- lineages: {}".format(res["n_lineages"]), "",
         "## Primary: gate-valid ordering minus same-multiset scramble, memory state after passage", "",
         "- multivariate sign-flip p {:.6g}; primary criterion met: {}".format(res["primary"]["p"], res["primary_ok"])]
    for k, v in res["primary"]["components"].items():
        L.append("  - {}: mean {:+.5f}, d_z {:+.2f}, p {:.4g}, Holm p {:.4g}".format(k, v["mean"], v["d_z"], v["p_two_sided"], v["holm_p"]))
    L += ["", "## Negative control: scramble set A minus scramble set B", "",
          "- multivariate p {:.4g}; control satisfied (p > 0.05): {}".format(res["null_contrast"]["p"], res["null_contrast_ok"])]
    for k, v in res["null_contrast"]["components"].items():
        L.append("  - {}: mean {:+.5f}, d_z {:+.2f}, p {:.4g}".format(k, v["mean"], v["d_z"], v["p_two_sided"]))
    L += ["", "## Dose-response across 84 forms, centred within zone-multiset family (descriptive)", ""]
    for k, v in res["dose_response_descriptive"].items():
        L.append("- {}: mean Spearman rho {:+.3f}, p {:.4g}".format(k, v["mean_rho"], v["p_two_sided"]))
    L += ["", "## Behavioural late release, valid minus scrambled (descriptive)", "",
          "- multivariate p {:.4g}".format(res["behavioural_late_release_descriptive"]["p"])]
    for k, v in res["behavioural_late_release_descriptive"]["components"].items():
        L.append("  - {}: mean {:+.5f}, Holm p {:.4g}".format(k, v["mean_difference"], v["holm_p"]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="experiments/block_b2p/results")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        CFG.update(SMOKE)
    for rel, expected in FROZEN.items():
        if sha256_file(os.path.join(ROOT, rel)) != expected:
            raise SystemExit("frozen hash mismatch: " + rel)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    res = run()
    res["meta"] = {"smoke": a.smoke, "runner_sha256": sha256_file(os.path.abspath(__file__)),
                   "block_b_runner_sha256": sha256_file(os.path.join(ROOT, "experiments/block_b/run.py")),
                   "registration_sha256": sha256_file(os.path.join(ROOT, "experiments/block_b2p/REGISTRATION.md"))
                   if os.path.exists(os.path.join(ROOT, "experiments/block_b2p/REGISTRATION.md")) else None,
                   "python": sys.version.split()[0], "numpy": np.__version__}
    write_json(os.path.join(out, "B2PRIME.json"), res)
    report(res, os.path.join(out, "REPORT.md"))
    print(json.dumps({"verdict": res["verdict"], "n": res["n_lineages"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
