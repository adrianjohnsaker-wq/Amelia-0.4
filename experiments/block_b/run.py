#!/usr/bin/env python3
"""Block B: germinality with the Warp passage as germ.

B1  passage-length dose-response (threshold versus leaky integration versus proportional drive)
B2  passage-form specificity (decoding of gate-walk forms versus order-scrambled twins)
B3i terminality contrast (canonical 3::6 passage versus WARP_OPEN passage)
B3ii rank of the canonical passage trace among degree-preserving rewires (secondary, descriptive)

Registration: experiments/block_b/REGISTRATION.md. Frozen runners are loaded unchanged.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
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

from DynamicNumogram import DynamicNumogramProcess, edge_set  # noqa: E402


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


p317 = load_module("p317_frozen_bb", "experiments/p317/run.py")
wt1 = load_module("warp_t1_frozen_bb", "experiments/warp_t1/run.py")
wt2 = load_module("warp_t2_frozen_bb", "experiments/warp_t2/run.py")

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
    "experiments/warp_t1/run.py": "e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819",
    "experiments/warp_t2/run.py": "39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd",
}

KEYS = wt2.WINDOW_KEYS
LENGTHS = (1, 2, 3, 5, 8, 13, 21, 32)
FAMILY_ALPHA = 0.05 / 6.0
DZ_MIN = 0.25
FORM_LEN = 8
N_FORMS = 6

REG = dict(
    N_TARGET=192, MAX_CAND=400, MIN_REMAINING=31,
    SEED_B=3960000, PROBE_B=3965000, FORM_SEED=3970000, PERM_B2=3972000, BOOT_SEED=3974000,
    REWIRE_B=3976000, N_REWIRES=99, N_B3II=48, B3II_MIN_VALID=24,
    DRAWS=50000, B2_PERMS=5000, BOOTS=1000, MV_SEED=3978000,
)
SMOKE = dict(
    N_TARGET=8, MAX_CAND=40, MIN_REMAINING=31,
    SEED_B=3999000, PROBE_B=3999300, FORM_SEED=3999500, PERM_B2=3999600, BOOT_SEED=3999700,
    REWIRE_B=3999800, N_REWIRES=4, N_B3II=6, B3II_MIN_VALID=3,
    DRAWS=200, B2_PERMS=100, BOOTS=40, MV_SEED=3999900,
)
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


# ---------------------------------------------------------------- forms

def gate_walk(rng, start, edges, length):
    walk = [start]
    while len(walk) < length:
        options = sorted(t for (s, t) in edges if s == walk[-1] and t != s)
        walk.append(rng.choice(options))
    return walk


def make_forms():
    edges = edge_set(p317.clone_gates())
    intact, scrambled = [], []
    k = 0
    attempt = 0
    while len(intact) < N_FORMS:
        rng = random.Random(CFG["FORM_SEED"] + 1000 * k + attempt)
        attempt += 1
        start = rng.choice(sorted({s for (s, t) in edges if s != t}))
        walk = gate_walk(rng, start, edges, FORM_LEN)
        if len(set(walk)) < 5 or any(sorted(walk) == sorted(w) for w in intact):
            continue
        intact.append(walk)
        k += 1
    for k, walk in enumerate(intact):
        for attempt in range(100000):
            rng = random.Random(CFG["FORM_SEED"] + 500000 + 1000 * k + attempt)
            cand = walk[:]
            rng.shuffle(cand)
            moved = sum(1 for a, b in zip(cand, walk) if a != b)
            gate_pairs = sum(1 for a, b in zip(cand, cand[1:]) if (a, b) in edges and a != b)
            if moved >= 6 and gate_pairs <= 2 and all(cand != w for w in intact + scrambled):
                scrambled.append(cand)
                break
        else:
            raise RuntimeError("no scramble found for form {}".format(k))
    return intact, scrambled, edges


# ---------------------------------------------------------------- lineages

def make_probe(index, forbidden):
    seed = CFG["PROBE_B"] + index
    matrix = p317.transition_matrix(seed)
    for attempt in range(10000):
        tape = p317.sample_markov_tape(matrix, seed + 1000000 + attempt, 64)
        if not (p317.ngrams(tape, 4) & forbidden):
            return tape
    raise RuntimeError("probe rejection exhausted")


def build_lineages(forms_intact, forms_scr):
    out, tried = [], 0
    for index in range(CFG["MAX_CAND"]):
        if len(out) >= CFG["N_TARGET"]:
            break
        tried += 1
        seed = CFG["SEED_B"] + index
        e = wt1.first_entry(seed)
        if e is None or len(e["remaining"]) < CFG["MIN_REMAINING"]:
            continue
        inputs = [int(e["input"])] + [int(x) for x in e["remaining"][:CFG["MIN_REMAINING"]]]
        try:
            wt2.passage_nonwarp(e["pre"], inputs)
        except Exception:
            continue
        forbidden = set(p317.ngrams(inputs, 4))
        for f in forms_intact + forms_scr:
            forbidden |= p317.ngrams([inputs[0]] + list(f), 4)
        probe = make_probe(index, forbidden)
        out.append({"index": index, "seed": seed, "e": e, "inputs": inputs, "probe": probe})
    return out, tried


def release(pre, memory, tensor, seed, probe):
    shell = wt2.release_shell(pre, memory, tensor, seed)
    return wt2.run_release(shell, probe)["late"]


def vec(d):
    return np.array([float(d[k]) for k in KEYS])


def passage_open(pre, input_zone, target, rest):
    p = copy.deepcopy(pre)
    wt1.forced_step(p, input_zone, target, "normal")
    wt1.open_warp_after_entry(p)
    for s in rest:
        p.step(int(s))
    return p


def d_z(diffs):
    sd = statistics.stdev(diffs) if len(diffs) > 1 else 0.0
    return statistics.mean(diffs) / sd if sd > 1e-12 else 0.0


def conjunction(mv, alpha):
    surv = [k for k, v in mv["components"].items() if v["holm_p"] <= 0.05]
    return mv["p"] <= alpha and bool(surv), surv


# ---------------------------------------------------------------- B1

def aicc(rss, n, k):
    rss = max(rss, 1e-300)
    return n * math.log(rss / n) + 2 * k + 2.0 * k * (k + 1) / max(1, n - k - 1)


TAUS = np.geomspace(0.5, 64.0, 60)
HS = (1.5, 2.0, 3.0, 4.0, 6.0)
KS = np.geomspace(1.0, 32.0, 40)


def fit_models(Ls, y):
    Ls = np.asarray(Ls, float)
    y = np.asarray(y, float)
    n = len(y)
    b = float(Ls @ y) / float(Ls @ Ls)
    lin = {"rss": float(((y - b * Ls) ** 2).sum()), "k": 1, "b": b}
    exp = None
    for tau in TAUS:
        f = 1 - np.exp(-Ls / tau)
        A = float(f @ y) / float(f @ f)
        rss = float(((y - A * f) ** 2).sum())
        if exp is None or rss < exp["rss"]:
            exp = {"rss": rss, "k": 2, "A": A, "tau": float(tau)}
    hill = None
    for h in HS:
        for K in KS:
            f = Ls ** h / (K ** h + Ls ** h)
            A = float(f @ y) / float(f @ f)
            rss = float(((y - A * f) ** 2).sum())
            if hill is None or rss < hill["rss"]:
                hill = {"rss": rss, "k": 3, "A": A, "K": float(K), "h": float(h)}
    for m in (lin, exp, hill):
        m["aicc"] = aicc(m["rss"], n, m["k"])
    return {"lin": lin, "exp": exp, "hill": hill}


def b1_lineage(L):
    pre, e, inputs, probe, seed = L["e"]["pre"], L["e"], L["inputs"], L["probe"], L["seed"]
    base_tensor = list(pre.deformation_tensor)
    row = {"baseline": vec(release(pre, pre.memory, base_tensor, seed, probe)), "warp": [], "nonwarp": []}
    for n_events in LENGTHS:
        real, _ = wt2.passage_real(pre, inputs[0], e["target"], inputs[1:n_events])
        row["warp"].append(vec(release(pre, real.memory, real.deformation_tensor, seed, probe)))
        nw = wt2.passage_nonwarp(pre, inputs[:n_events])
        row["nonwarp"].append(vec(release(pre, nw.memory, nw.deformation_tensor, seed, probe)))
    return row


def run_b1(lineages):
    rows = [b1_lineage(L) for L in lineages]
    n = len(rows)
    base = np.stack([r["baseline"] for r in rows])
    W = np.stack([np.stack(r["warp"]) for r in rows])      # n, len, F
    NW = np.stack([np.stack(r["nonwarp"]) for r in rows])
    allv = np.concatenate([base[:, None, :], W, NW], axis=1).reshape(-1, len(KEYS))
    scale = allv.std(axis=0, ddof=1)
    scale = np.where(scale > 1e-12, scale, np.inf)
    DW = np.sqrt((((W - base[:, None, :]) / scale) ** 2).sum(-1))   # n, len
    DN = np.sqrt((((NW - base[:, None, :]) / scale) ** 2).sum(-1))
    E, En = DW.mean(0), DN.mean(0)
    wt2.DRAWS = CFG["DRAWS"]
    last = len(LENGTHS) - 1
    mv_resp = wt2.multivar([dict(zip(KEYS, W[i, last])) for i in range(n)], [dict(zip(KEYS, base[i])) for i in range(n)],
                           CFG["MV_SEED"], CFG["MV_SEED"] + 100)
    resp_ok, resp_surv = conjunction(mv_resp, FAMILY_ALPHA)
    mv_spec = wt2.multivar([dict(zip(KEYS, W[i, last])) for i in range(n)], [dict(zip(KEYS, NW[i, last])) for i in range(n)],
                           CFG["MV_SEED"] + 1, CFG["MV_SEED"] + 140)
    spec_ok, spec_surv = conjunction(mv_spec, FAMILY_ALPHA)

    full = fit_models(LENGTHS, E)
    full_x = fit_models(LENGTHS, E - En)
    rng = np.random.default_rng(CFG["BOOT_SEED"])
    wins = {"lin": 0, "exp": 0, "hill": 0}
    hill_clear = 0
    for _ in range(CFG["BOOTS"]):
        idx = rng.integers(0, n, n)
        fit = fit_models(LENGTHS, DW[idx].mean(0))
        best = min(fit, key=lambda k: fit[k]["aicc"])
        wins[best] += 1
        if fit["hill"]["aicc"] + 10 <= fit["exp"]["aicc"] and fit["hill"]["aicc"] + 10 <= fit["lin"]["aicc"]:
            hill_clear += 1
    B = float(CFG["BOOTS"])
    frac = {k: v / B for k, v in wins.items()}
    f_hill_clear = hill_clear / B
    hill = full["hill"]
    if not resp_ok:
        verdict = "NO_RESPONSE"
    elif f_hill_clear >= 0.95 and hill["h"] >= 2.0 and 2.0 <= hill["K"] <= 21.0:
        verdict = "GERMINATION_THRESHOLD"
    elif frac["lin"] >= 0.95:
        verdict = "PROPORTIONAL_DRIVE"
    elif frac["exp"] >= 0.95:
        verdict = "LEAKY_INTEGRATION"
    else:
        verdict = "INDETERMINATE"
    return {
        "test": "B1", "n_lineages": n, "lengths": list(LENGTHS), "verdict": verdict,
        "responsive": resp_ok, "responsive_components": resp_surv, "responsive_p": mv_resp["p"],
        "warp_specific_at_32": spec_ok, "warp_specific_components": spec_surv, "warp_specific_p": mv_spec["p"],
        "E_warp": E.tolist(), "E_nonwarp": En.tolist(),
        "entry_share_E1_over_E32": float(E[0] / E[last]) if E[last] > 0 else None,
        "fit_full": full, "fit_excess": full_x,
        "bootstrap": {"n": CFG["BOOTS"], "best_model_fraction": frac, "hill_clear_margin_fraction": f_hill_clear},
    }


# ---------------------------------------------------------------- B2

def decode(X):
    n, K, _ = X.shape
    S = X.sum(axis=0)
    C = (S[None] - X) / (n - 1)
    d = ((X[:, :, None, :] - C[:, None, :, :]) ** 2).sum(-1)
    pred = d.argmin(-1)
    return (pred == np.arange(K)[None]).mean(axis=1)


def prep(R):
    Xc = R - R.mean(axis=1, keepdims=True)
    s = Xc.reshape(-1, Xc.shape[-1]).std(axis=0, ddof=1)
    s = np.where(s > 1e-12, s, np.inf)
    return Xc / s


def run_b2(lineages, forms_intact, forms_scr):
    RI, RS = [], []
    for L in lineages:
        pre, e, inputs, probe, seed = L["e"]["pre"], L["e"], L["inputs"], L["probe"], L["seed"]
        ri, rs = [], []
        for f in forms_intact:
            p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
            ri.append(vec(release(pre, p.memory, p.deformation_tensor, seed, probe)))
        for f in forms_scr:
            p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
            rs.append(vec(release(pre, p.memory, p.deformation_tensor, seed, probe)))
        RI.append(np.stack(ri))
        RS.append(np.stack(rs))
    RI, RS = np.stack(RI), np.stack(RS)
    XI, XS = prep(RI), prep(RS)
    n = RI.shape[0]
    accI, accS = decode(XI), decode(XS)
    rng = np.random.default_rng(CFG["PERM_B2"])
    ge_i = ge_s = 0
    for _ in range(CFG["B2_PERMS"]):
        perm = np.stack([rng.permutation(N_FORMS) for _ in range(n)])
        ge_i += decode(np.take_along_axis(XI, perm[:, :, None], axis=1)).mean() >= accI.mean() - 1e-12
        ge_s += decode(np.take_along_axis(XS, perm[:, :, None], axis=1)).mean() >= accS.mean() - 1e-12
    p_intact = (1 + ge_i) / (1 + CFG["B2_PERMS"])
    p_scr = (1 + ge_s) / (1 + CFG["B2_PERMS"])
    diffs = (accI - accS).tolist()
    wt2.DRAWS = CFG["DRAWS"]
    p_order = wt2.signflip_p(diffs, CFG["PERM_B2"] + 50, False)
    dz = d_z(diffs)
    chance = 1.0 / N_FORMS
    p_b2 = max(p_intact, p_order)
    passed = (p_intact <= FAMILY_ALPHA and p_order <= FAMILY_ALPHA and statistics.mean(diffs) > 0 and dz >= DZ_MIN)
    return {
        "test": "B2", "n_lineages": n, "chance": chance,
        "forms_intact": forms_intact, "forms_scrambled": forms_scr,
        "acc_intact": float(accI.mean()), "acc_scrambled": float(accS.mean()),
        "p_intact_vs_permutation": p_intact, "p_scrambled_vs_permutation_descriptive": p_scr,
        "mean_acc_difference": statistics.mean(diffs), "p_order_effect": p_order, "d_z_order_effect": dz,
        "p_b2": p_b2, "family_alpha": FAMILY_ALPHA, "verdict": "PASS" if passed else "FAIL",
    }


# ---------------------------------------------------------------- B3i

def run_b3i(lineages):
    canon, opened, left_warp = [], [], 0
    for L in lineages:
        pre, e, inputs, probe, seed = L["e"]["pre"], L["e"], L["inputs"], L["probe"], L["seed"]
        real, _ = wt2.passage_real(pre, inputs[0], e["target"], inputs[1:5])
        op = passage_open(pre, inputs[0], e["target"], inputs[1:5])
        if op.current_zone not in (3, 6):
            left_warp += 1
        canon.append(release(pre, real.memory, real.deformation_tensor, seed, probe))
        opened.append(release(pre, op.memory, op.deformation_tensor, seed, probe))
    wt2.DRAWS = CFG["DRAWS"]
    mv = wt2.multivar(canon, opened, CFG["MV_SEED"] + 2, CFG["MV_SEED"] + 160)
    ok, surv = conjunction(mv, FAMILY_ALPHA)
    dzs = {}
    for k in KEYS:
        dzs[k] = d_z([a[k] - b[k] for a, b in zip(canon, opened)])
    big = [k for k in surv if abs(dzs[k]) >= DZ_MIN]
    verdict = "PASS" if (ok and big) else "FAIL"
    return {
        "test": "B3i", "n_lineages": len(lineages), "multivariate_p": mv["p"], "surviving_components": surv,
        "components_with_dz_at_least_0.25": big, "d_z": dzs, "open_left_warp_fraction": left_warp / len(lineages),
        "components": mv["components"], "family_alpha": FAMILY_ALPHA, "verdict": verdict,
    }


# ---------------------------------------------------------------- B3ii

def first_entry_g(seed, gates):
    dev, post = p317.make_tapes(seed)
    tape = dev + post
    p = DynamicNumogramProcess(gates=gates, current_zone=seed % 10)
    for idx, sym in enumerate(tape):
        before = copy.deepcopy(p)
        source = p.current_zone
        out = p.step(int(sym))
        target = int(out["to_zone"])
        if source not in (3, 6) and target in (3, 6):
            rest = tape[idx + 1: idx + 33]
            if len(rest) < 4:
                return None
            return {"input": int(sym), "target": target, "pre": before, "remaining": [int(x) for x in rest]}
    return None


def passage_distance_vectors(seed, gates, index):
    e = first_entry_g(seed, gates)
    if e is None:
        return None
    inputs = [e["input"]] + e["remaining"][:4]
    forbidden = set(p317.ngrams(inputs, 4))
    probe = make_probe(index, forbidden)
    pre = e["pre"]
    real, _ = wt2.passage_real(pre, inputs[0], e["target"], inputs[1:5])
    w = vec(release(pre, real.memory, real.deformation_tensor, seed, probe))
    b = vec(release(pre, pre.memory, list(pre.deformation_tensor), seed, probe))
    return w, b


def run_b3ii(lineages, shard, shards):
    use = lineages[:CFG["N_B3II"]]
    canon = [passage_distance_vectors(L["seed"], None, L["index"]) for L in use]
    canon = [c for c in canon if c is not None]
    allv = np.stack([x for c in canon for x in c])
    scale = allv.std(axis=0, ddof=1)
    scale = np.where(scale > 1e-12, scale, np.inf)

    def effect(vs):
        return float(np.mean([np.sqrt((((w - b) / scale) ** 2).sum()) for w, b in vs]))

    E_canon = effect(canon)
    rewires = []
    for j in range(CFG["N_REWIRES"]):
        if j % shards != shard:
            continue
        gates = p317.rewired_gates(CFG["REWIRE_B"] + j)
        vs = [passage_distance_vectors(L["seed"], gates, L["index"]) for L in use]
        vs = [v for v in vs if v is not None]
        rewires.append({"j": j, "n_valid": len(vs), "E": effect(vs) if len(vs) >= CFG["B3II_MIN_VALID"] else None})
    return {"test": "B3ii_shard", "shard": shard, "shards": shards, "n_canonical_valid": len(canon),
            "E_canonical": E_canon, "rewires": rewires}


# ---------------------------------------------------------------- gate

def cmd_gate(out):
    res = {}
    for name in ("B1", "B2", "B3i"):
        path = os.path.join(out, name + ".json")
        res[name] = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
    shards = []
    for fn in sorted(os.listdir(out)):
        if fn.startswith("B3ii_shard"):
            shards.append(json.load(open(os.path.join(out, fn), encoding="utf-8")))
    b3ii = None
    if shards:
        Ec = shards[0]["E_canonical"]
        es = [r["E"] for s in shards for r in s["rewires"] if r["E"] is not None]
        ge = sum(1 for x in es if x >= Ec - 1e-15)
        b3ii = {"E_canonical": Ec, "n_rewires_valid": len(es), "n_rewires_ge_canonical": ge,
                "rank_p": (1 + ge) / (1 + len(es)) if es else None,
                "canonical_exceeds_all": bool(es) and ge == 0,
                "rewire_E_min": min(es) if es else None, "rewire_E_max": max(es) if es else None,
                "rewire_E_mean": statistics.mean(es) if es else None}
        res["B3ii"] = b3ii
    gate = {k: (v["verdict"] if v and "verdict" in v else None) for k, v in res.items() if k != "B3ii"}
    gate["B3ii_canonical_exceeds_all_rewires"] = b3ii["canonical_exceeds_all"] if b3ii else None
    write_json(os.path.join(out, "BLOCKB.json"), gate)
    L = ["# Block B result", ""]
    b1 = res["B1"]
    if b1:
        L += ["## B1 passage-length dose-response", "",
              "- verdict: **{}**".format(b1["verdict"]),
              "- responsive at 32 events: {} (p {:.6g}); Warp-specific against matched non-Warp passage at 32 events: {} (p {:.6g})".format(
                  b1["responsive"], b1["responsive_p"], b1["warp_specific_at_32"], b1["warp_specific_p"]),
              "- effect magnitude by passage length {}: {}".format(b1["lengths"], ", ".join("{:.3f}".format(x) for x in b1["E_warp"])),
              "- matched non-Warp passage: {}".format(", ".join("{:.3f}".format(x) for x in b1["E_nonwarp"])),
              "- entry share (one event over 32 events): {:.3f}".format(b1["entry_share_E1_over_E32"] or 0.0),
              "- bootstrap best-model fractions {}; Hill clear-margin fraction {:.3f}".format(
                  b1["bootstrap"]["best_model_fraction"], b1["bootstrap"]["hill_clear_margin_fraction"]),
              "- full-data Hill fit: h {:.1f}, K {:.2f}; exponential tau {:.2f}".format(
                  b1["fit_full"]["hill"]["h"], b1["fit_full"]["hill"]["K"], b1["fit_full"]["exp"]["tau"]), ""]
    b2 = res["B2"]
    if b2:
        L += ["## B2 form specificity", "",
              "- verdict: **{}**".format(b2["verdict"]),
              "- decoding accuracy, intact gate-walk forms {:.3f}, order-scrambled twins {:.3f} (chance {:.3f})".format(
                  b2["acc_intact"], b2["acc_scrambled"], b2["chance"]),
              "- intact against permutation null p {:.6g}; order effect (intact minus scrambled) p {:.6g}, d_z {:.3f}".format(
                  b2["p_intact_vs_permutation"], b2["p_order_effect"], b2["d_z_order_effect"]), ""]
    b3 = res["B3i"]
    if b3:
        L += ["## B3i terminality contrast", "",
              "- verdict: **{}**".format(b3["verdict"]),
              "- multivariate p {:.6g}; surviving components {}; with d_z >= 0.25: {}".format(
                  b3["multivariate_p"], b3["surviving_components"], b3["components_with_dz_at_least_0.25"]),
              "- fraction of open-topology passages that left the Warp pair: {:.3f}".format(b3["open_left_warp_fraction"]), ""]
    if b3ii:
        L += ["## B3ii canonical against degree-preserving rewires (secondary, descriptive)", "",
              "- canonical trace magnitude {:.4f}; rewires valid {}; rewires at or above canonical {}; rank p {}".format(
                  b3ii["E_canonical"], b3ii["n_rewires_valid"], b3ii["n_rewires_ge_canonical"],
                  "{:.4f}".format(b3ii["rank_p"]) if b3ii["rank_p"] is not None else "n/a"),
              "- rewire magnitude range {:.4f} to {:.4f}, mean {:.4f}".format(
                  b3ii["rewire_E_min"] or 0.0, b3ii["rewire_E_max"] or 0.0, b3ii["rewire_E_mean"] or 0.0), ""]
    L += ["No result is repaired by a second run on different seeds."]
    with open(os.path.join(out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    write_json(os.path.join(out, "COMBINED.json"), res)
    print(json.dumps(gate, indent=2, sort_keys=True))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=["b1", "b2", "b3i", "b3ii", "gate"])
    ap.add_argument("--out", default="experiments/block_b/results")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    if a.smoke:
        CFG.update(SMOKE)
    if a.test == "gate":
        return cmd_gate(out)

    for rel, expected in FROZEN.items():
        if sha256_file(os.path.join(ROOT, rel)) != expected:
            raise SystemExit("frozen hash mismatch: " + rel)
    wt2.DRAWS = CFG["DRAWS"]
    forms_i, forms_s, _ = make_forms()
    lineages, tried = build_lineages(forms_i, forms_s)
    meta = {"smoke": a.smoke, "candidates_tried": tried, "eligible": len(lineages),
            "lineage_indices": [L["index"] for L in lineages],
            "runner_sha256": sha256_file(os.path.abspath(__file__)),
            "registration_sha256": sha256_file(os.path.join(ROOT, "experiments/block_b/REGISTRATION.md")),
            "python": sys.version.split()[0], "numpy": np.__version__}
    if len(lineages) < CFG["N_TARGET"]:
        write_json(os.path.join(out, a.test.upper() + ".json"),
                   {"test": a.test, "verdict": "INSUFFICIENT_LINEAGES", "meta": meta})
        print("INSUFFICIENT_LINEAGES", len(lineages))
        return 0
    if a.test == "b1":
        res = run_b1(lineages)
        name = "B1.json"
    elif a.test == "b2":
        res = run_b2(lineages, forms_i, forms_s)
        name = "B2.json"
    elif a.test == "b3i":
        res = run_b3i(lineages)
        name = "B3i.json"
    else:
        res = run_b3ii(lineages, a.shard, a.shards)
        name = "B3ii_shard{}.json".format(a.shard)
    res["meta"] = meta
    write_json(os.path.join(out, name), res)
    print(json.dumps({k: res[k] for k in res if k in ("test", "verdict", "responsive", "acc_intact", "acc_scrambled",
                                                      "multivariate_p", "E_canonical", "n_lineages")}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
