#!/usr/bin/env python3
"""Block C: individuation, persistence and agency on the Python substrate.

C1  individuation: re-identification of developed lineages across probe change, state noise and continued life
C2  equifinality: identity recovery after lesioning the most-used arc of the developmental route
C3  transplant and ablation of ProcessFieldMemory into a naive host (confirmatory)
C4  anticipation: forecast of next-window organisation from pattern descriptors

Registration: experiments/block_c/REGISTRATION.md. Frozen runners are loaded unchanged.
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

from DynamicNumogram import DynamicNumogramProcess, IntegratedMemorySystem  # noqa: E402


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


p317 = load_module("p317_frozen_bc", "experiments/p317/run.py")
wt1 = load_module("warp_t1_frozen_bc", "experiments/warp_t1/run.py")
wt2 = load_module("warp_t2_frozen_bc", "experiments/warp_t2/run.py")

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
    "experiments/warp_t1/run.py": "e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819",
    "experiments/warp_t2/run.py": "39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd",
}

KEYS = wt2.WINDOW_KEYS
BEH = ("zone_entropy", "transition_entropy", "distinct_zones", "distinct_4grams", "non_echo_breadth", "warp_occupancy")
SIGMAS = (0.0, 0.05, 0.1, 0.2, 0.4, 0.8)
DRIFTS = (1, 2, 4, 8, 16, 32, 64, 128)
FAMILY_ALPHA = 0.05 / 6.0
DZ_MIN = 0.25

REG = dict(N=192, N_NULL=96, N_REWIRES=24, SEED=3980000, PROBE=3985000, NOISE=3986000, PERM=3987000,
           REWIRE=3988000, BOOT=3989000, PERMS=2000, DRAWS=50000, BOOTS=2000, C4_WINDOW=32)
SMOKE = dict(N=10, N_NULL=6, N_REWIRES=3, SEED=3999000, PROBE=3999200, NOISE=3999300, PERM=3999400,
             REWIRE=3999500, BOOT=3999600, PERMS=100, DRAWS=200, BOOTS=100, C4_WINDOW=32)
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


# ---------------------------------------------------------------- shared machinery

def probe(j):
    seed = CFG["PROBE"] + j
    return p317.sample_markov_tape(p317.transition_matrix(seed * 17 + 5), seed * 31 + 9, 64)


def develop(seed, gates=None, steps=128, inputs=None):
    dev, post = p317.make_tapes(seed)
    tape = list(inputs) if inputs is not None else list(dev)
    p = DynamicNumogramProcess(gates=gates, current_zone=seed % 10)
    path = []
    for s in tape[:steps]:
        out = p.step(int(s))
        path.append(int(out["to_zone"]))
    return p, path, post


BASE = None


def base_process():
    global BASE
    if BASE is None:
        BASE = DynamicNumogramProcess(current_zone=0)
    return BASE


def signature(proc, pr):
    shell = wt2.release_shell(base_process(), proc.memory, list(proc.deformation_tensor), 0)
    r = wt2.run_release(shell, pr)
    return np.array([float(r["early"][k]) for k in KEYS] + [float(r["late"][k]) for k in KEYS])


def perturb(proc, sigma, rng):
    p = copy.deepcopy(proc)
    if sigma <= 0:
        return p
    p.deformation_tensor = [float(x) * (1 + sigma * rng.gauss(0, 1)) for x in p.deformation_tensor]
    m = p.memory
    m.zone_strain_history = [min(1.0, max(0.0, x * (1 + sigma * rng.gauss(0, 1)))) for x in m.zone_strain_history]
    m.hysteresis_tension = min(0.95, max(0.02, m.hysteresis_tension * (1 + sigma * rng.gauss(0, 1))))
    for ev in m.events:
        ev["fluxDelta"] = min(0.18, max(0.005, float(ev["fluxDelta"]) * (1 + sigma * rng.gauss(0, 1))))
        ev["phaseCoherence"] = min(1.0, max(0.05, float(ev["phaseCoherence"]) * (1 + sigma * rng.gauss(0, 1))))
    return p


def reid(R, Q):
    """Nearest-reference identification after removing each set's cohort mean (a common probe or perturbation offset)."""
    s = R.std(axis=0, ddof=1)
    s = np.where(s > 1e-12, s, np.inf)
    R = R - R.mean(axis=0)
    Q = Q - Q.mean(axis=0)
    d = (((Q[:, None, :] - R[None, :, :]) / s) ** 2).sum(-1)
    pred = d.argmin(1)
    return float((pred == np.arange(len(R))).mean()), pred


def perm_p(R, Q, obs, rng, B):
    ge = 0
    n = len(R)
    s = R.std(axis=0, ddof=1)
    s = np.where(s > 1e-12, s, np.inf)
    R = R - R.mean(axis=0)
    Q = Q - Q.mean(axis=0)
    d = (((Q[:, None, :] - R[None, :, :]) / s) ** 2).sum(-1)
    pred = d.argmin(1)
    for _ in range(B):
        perm = rng.permutation(n)
        ge += (pred == perm).mean() >= obs - 1e-12
    return (1 + ge) / (1 + B)


def d_z(xs):
    sd = statistics.stdev(xs) if len(xs) > 1 else 0.0
    return statistics.mean(xs) / sd if sd > 1e-12 else 0.0


# ---------------------------------------------------------------- C1

def c1_lineage(seed, gates, pa, pb, noise_seed, full):
    p, _, post = develop(seed, gates)
    ref = signature(p, pa)
    out = {"ref": ref}
    rng = random.Random(noise_seed)
    sig_levels = SIGMAS if full else (0.2,)
    out["sigma"] = {}
    for s in sig_levels:
        out["sigma"][s] = signature(perturb(p, s, rng), pb)
    out["drift"] = {}
    q = copy.deepcopy(p)
    done = 0
    drift_levels = DRIFTS if full else (16,)
    for k in drift_levels:
        for sym in post[done:k]:
            q.step(int(sym))
        done = k
        out["drift"][k] = signature(q, pb)
    return out


def run_c1(full_n):
    pa, pb = probe(0), probe(1)
    rows = [c1_lineage(CFG["SEED"] + i, None, pa, pb, CFG["NOISE"] + i, True) for i in range(full_n)]
    R = np.stack([r["ref"] for r in rows])
    n = len(R)
    chance = 1.0 / n
    rng = np.random.default_rng(CFG["PERM"])
    res = {"test": "C1", "n": n, "chance": chance, "sigma": {}, "drift": {}}
    for s in SIGMAS:
        Q = np.stack([r["sigma"][s] for r in rows])
        rate, _ = reid(R, Q)
        res["sigma"][str(s)] = {"rate": rate, "perm_p": perm_p(R, Q, rate, rng, CFG["PERMS"])}
    for k in DRIFTS:
        Q = np.stack([r["drift"][k] for r in rows])
        rate, _ = reid(R, Q)
        res["drift"][str(k)] = {"rate": rate, "perm_p": perm_p(R, Q, rate, rng, CFG["PERMS"])}
    r0 = res["sigma"]["0.0"]["rate"]
    mid = (r0 + chance) / 2.0
    half = None
    for k in DRIFTS:
        if res["drift"][str(k)]["rate"] <= mid:
            half = k
            break
    res["rate_cross_probe"] = r0
    res["rate_sigma_0.2"] = res["sigma"]["0.2"]["rate"]
    res["half_life_steps"] = half
    ok = (res["sigma"]["0.0"]["perm_p"] <= 0.01 and res["sigma"]["0.2"]["perm_p"] <= 0.01
          and res["drift"]["8"]["perm_p"] <= 0.01)
    res["verdict"] = "PASS" if ok else "FAIL"
    return res


def run_c1null(shard, shards):
    pa, pb = probe(0), probe(1)
    n = CFG["N_NULL"]

    def rates(gates):
        rows = [c1_lineage(CFG["SEED"] + i, gates, pa, pb, CFG["NOISE"] + i, False) for i in range(n)]
        R = np.stack([r["ref"] for r in rows])
        a, _ = reid(R, np.stack([r["sigma"][0.2] for r in rows]))
        b, _ = reid(R, np.stack([r["drift"][16] for r in rows]))
        return {"rate_sigma_0.2": a, "rate_drift_16": b}

    out = {"test": "C1null_shard", "shard": shard, "canonical": rates(None), "rewires": []}
    for j in range(CFG["N_REWIRES"]):
        if j % shards != shard:
            continue
        gates = p317.rewired_gates(CFG["REWIRE"] + j)
        out["rewires"].append({"j": j, **rates(gates)})
    return out


# ---------------------------------------------------------------- C2

def eligible_arc(p, gates_list):
    open_non_self = {}
    for g in gates_list:
        if bool(g["isOpen"]) and int(g["source"]) != int(g["target"]):
            open_non_self.setdefault(int(g["source"]), []).append(int(g["target"]))
    best = None
    for s in range(10):
        for t in range(10):
            if s == t or t not in open_non_self.get(s, []) or len(open_non_self[s]) < 2:
                continue
            c = p.transition_counts[s][t]
            if c > 0 and (best is None or c > best[0]):
                best = (c, s, t)
    return None if best is None else (best[1], best[2])


def detour(a, b):
    div = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
    if div is None:
        return None, None, False
    run = 0
    for i in range(div, len(a)):
        run = run + 1 if a[i] == b[i] else 0
        if run >= 4:
            return div, i - 3 - div, True
    return div, len(a) - div, False


def c2_rows(n, gates):
    pa, pb = probe(0), probe(1)
    base_gates = gates if gates is not None else p317.clone_gates()
    rows = []
    for i in range(n):
        seed = CFG["SEED"] + i
        p, path, _ = develop(seed, gates)
        arc = eligible_arc(p, base_gates)
        row = {"ref": signature(p, pa), "cross": signature(p, pb), "arc": arc}
        if arc is None:
            row["les"] = None
        else:
            lg = [dict(g) for g in base_gates]
            for g in lg:
                if int(g["source"]) == arc[0] and int(g["target"]) == arc[1]:
                    g["isOpen"] = False
            q, qpath, _ = develop(seed, lg)
            div, length, merged = detour(path, qpath)
            row.update({"les": signature(q, pb), "div": div, "detour": length, "merged": merged})
        rows.append(row)
    return rows


def c2_stats(rows, perm_rng=None):
    keep = [i for i, r in enumerate(rows) if r["les"] is not None]
    out = {"n": len(rows), "n_lesioned": len(keep)}
    if len(keep) < 3:
        out.update({"recovery_rate": 0.0, "route_changed_fraction": 0.0, "rate_recovered_by_changed_route": 0.0,
                    "merged_fraction": 0.0, "mean_detour": 0.0, "unlesioned_cross_probe_rate": 0.0})
        return out
    Rk = np.stack([rows[i]["ref"] for i in keep])
    Lq = np.stack([rows[i]["les"] for i in keep])
    Ck = np.stack([rows[i]["cross"] for i in keep])
    rate, pred = reid(Rk, Lq)
    rec = pred == np.arange(len(keep))
    changed = np.array([rows[i]["div"] is not None for i in keep])
    out.update({"recovery_rate": rate, "chance": 1.0 / len(keep),
                "route_changed_fraction": float(changed.mean()),
                "rate_recovered_by_changed_route": float((rec & changed).mean()),
                "merged_fraction": float(np.mean([rows[i]["merged"] for i in keep])),
                "mean_detour": float(np.mean([rows[i]["detour"] for i in keep if rows[i]["detour"] is not None])),
                "unlesioned_cross_probe_rate": reid(Rk, Ck)[0]})
    if perm_rng is not None:
        out["recovery_perm_p"] = perm_p(Rk, Lq, rate, perm_rng, CFG["PERMS"])
    return out


def run_c2():
    rows = c2_rows(CFG["N"], None)
    res = c2_stats(rows, np.random.default_rng(CFG["PERM"] + 777))
    res["test"] = "C2"
    sub = c2_stats(rows[:CFG["N_NULL"]])
    res["canonical_subset"] = sub
    return res


def run_c2null(shard, shards):
    out = {"test": "C2null_shard", "shard": shard, "rewires": []}
    for j in range(CFG["N_REWIRES"]):
        if j % shards != shard:
            continue
        gates = p317.rewired_gates(CFG["REWIRE"] + j)
        out["rewires"].append({"j": j, **c2_stats(c2_rows(CFG["N_NULL"], gates))})
    return out


# ---------------------------------------------------------------- C3

def transplant(donor, mode, perm=None):
    m = copy.deepcopy(donor.memory)
    tensor = list(donor.deformation_tensor)
    cz = donor.current_zone
    vc = list(donor.zone_visit_counts)
    tc = [list(r) for r in donor.transition_counts]
    if mode in ("TRANS_ABL", "BOTH_ABL"):
        m.events = []
    if mode in ("MAG_ABL", "BOTH_ABL"):
        m.zone_strain_history = [0.0] * 10
    if mode == "NEUTRAL":
        m = IntegratedMemorySystem()
        tensor = [0.1] * 10
        vc = [0] * 10
        tc = [[0] * 10 for _ in range(10)]
        vc[cz] = 1
    if mode == "SCRAMBLED":
        for ev in m.events:
            ev["targetZone"] = perm[int(ev["targetZone"])]
            ev["fromZone"] = perm[int(ev["fromZone"])]
            if ev.get("inputZone") is not None:
                ev["inputZone"] = perm[int(ev["inputZone"])]
        ns = [0.0] * 10
        nt = [0.0] * 10
        nv = [0] * 10
        ntc = [[0] * 10 for _ in range(10)]
        for i in range(10):
            ns[perm[i]] = m.zone_strain_history[i]
            nt[perm[i]] = tensor[i]
            nv[perm[i]] = vc[i]
            for j in range(10):
                ntc[perm[i]][perm[j]] = tc[i][j]
        m.zone_strain_history, tensor, vc, tc, cz = ns, nt, nv, ntc, perm[cz]
    host = DynamicNumogramProcess(current_zone=cz)
    host.memory, host.deformation_tensor = m, tensor
    host.zone_visit_counts, host.transition_counts = vc, tc
    return host


def run_c3():
    probes = [probe(10 + j) for j in range(8)]
    arms = ("FULL", "TRANS_ABL", "MAG_ABL", "BOTH_ABL", "NEUTRAL", "SCRAMBLED", "ZERO0_DONOR")
    data = []
    for i in range(CFG["N"]):
        seed = CFG["SEED"] + i
        donor, _, _ = develop(seed)
        zero, _, _ = develop(seed, inputs=[0] * 128)
        pr = probes[i % 8]
        perm = p317.fixed_derangement(10, CFG["PERM"] + i)
        row = {"orbit": wt2.run_release(copy.deepcopy(donor), pr)["late"]}
        for a in arms:
            host = transplant(zero if a == "ZERO0_DONOR" else donor, "FULL" if a in ("FULL", "ZERO0_DONOR") else a, perm)
            row[a] = wt2.run_release(host, pr)["late"]
        data.append(row)
    allv = np.array([[float(r[a][k]) for k in KEYS] for r in data for a in ("orbit",) + arms])
    scale = allv.std(axis=0, ddof=1)
    scale = np.where(scale > 1e-12, scale, np.inf)

    def dist(r, a):
        return float(np.sqrt(sum(((float(r[a][k]) - float(r["orbit"][k])) / scale[j]) ** 2 for j, k in enumerate(KEYS))))

    D = {a: [dist(r, a) for r in data] for a in arms}
    wt2.DRAWS = CFG["DRAWS"]

    def contrast(a, b, seed):
        diffs = [x - y for x, y in zip(D[a], D[b])]
        return {"mean": statistics.mean(diffs), "d_z": d_z(diffs), "p": wt2.signflip_p(diffs, seed, False)}

    t1 = contrast("SCRAMBLED", "FULL", CFG["PERM"] + 900)
    t2 = contrast("BOTH_ABL", "FULL", CFG["PERM"] + 901)
    desc = {"NEUTRAL_minus_FULL": contrast("NEUTRAL", "FULL", CFG["PERM"] + 902),
            "TRANS_ABL_minus_FULL": contrast("TRANS_ABL", "FULL", CFG["PERM"] + 903),
            "MAG_ABL_minus_FULL": contrast("MAG_ABL", "FULL", CFG["PERM"] + 904),
            "ZERO0_DONOR_minus_FULL": contrast("ZERO0_DONOR", "FULL", CFG["PERM"] + 905),
            "NEUTRAL_minus_SCRAMBLED": contrast("NEUTRAL", "SCRAMBLED", CFG["PERM"] + 906)}
    ok1 = t1["p"] <= FAMILY_ALPHA and t1["mean"] > 0 and t1["d_z"] >= DZ_MIN
    ok2 = t2["p"] <= FAMILY_ALPHA and t2["mean"] > 0 and t2["d_z"] >= DZ_MIN
    return {"test": "C3", "n": len(data), "mean_distance_to_donor_orbit": {a: statistics.mean(D[a]) for a in arms},
            "full_beats_scrambled": t1, "ablation_removes_effect": t2, "descriptive": desc,
            "p_c3": max(t1["p"], t2["p"]), "family_alpha": FAMILY_ALPHA,
            "verdict": "PASS" if (ok1 and ok2) else "FAIL"}


# ---------------------------------------------------------------- C4

def beh6(zones, prev_zone, tape):
    edges = {}
    z = [prev_zone] + list(zones)
    for a, b in zip(z, z[1:]):
        edges[(a, b)] = edges.get((a, b), 0) + 1
    zc = {}
    for x in zones:
        zc[x] = zc.get(x, 0) + 1

    def ent(c):
        n = sum(c.values())
        return -sum((v / n) * math.log(v / n, 2) for v in c.values() if v) if n else 0.0

    r4 = p317.ngrams(zones, 4)
    return np.array([ent(zc), ent(edges), float(len(zc)), float(len(r4)),
                     float(len(r4 - p317.ngrams(tape, 4))), sum(1 for x in zones if x in (3, 6)) / max(1, len(zones))])


def state_vec(p):
    r = p.memory.read_memory_bias()
    return np.array(list(r.bias_vector) + [float(r.hysteresis_tension)] + list(map(float, p.memory.zone_strain_history))
                    + list(map(float, p.deformation_tensor)))


def markov_path(zones_hist, start, length, rng):
    cnt = np.full((10, 10), 0.5)
    for a, b in zip(zones_hist, zones_hist[1:]):
        cnt[a][b] += 1
    path, cur = [], start
    for _ in range(length):
        pr = cnt[cur] / cnt[cur].sum()
        cur = int(rng.choice(10, p=pr))
        path.append(cur)
    return path


def ridge(Xtr, Ytr, Xte, lam=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0, ddof=1)
    sd = np.where(sd > 1e-12, sd, 1.0)
    A = (Xtr - mu) / sd
    B = (Xte - mu) / sd
    ym = Ytr.mean(0)
    W = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ (Ytr - ym))
    return B @ W + ym


def run_c4():
    W = CFG["C4_WINDOW"]
    feats = {"P": [], "S": [], "M": []}
    targets, owner = [], []
    for i in range(CFG["N"]):
        seed = CFG["SEED"] + i
        dev, post = p317.make_tapes(seed)
        tape = dev + post
        p = DynamicNumogramProcess(current_zone=seed % 10)
        zones, states = [], []
        for t, s in enumerate(tape):
            out = p.step(int(s))
            zones.append(int(out["to_zone"]))
            if (t + 1) % W == 0:
                states.append(state_vec(p))
        nwin = len(tape) // W
        rng = np.random.default_rng(CFG["BOOT"] + i)
        beh, prevs = [], []
        for w in range(nwin):
            prev = zones[w * W - 1] if w else seed % 10
            beh.append(beh6(zones[w * W:(w + 1) * W], prev, tape))
            prevs.append(prev)
        for w in range(nwin - 1):
            sp = markov_path(zones[:(w + 1) * W], prevs[w], W, rng)
            feats["P"].append(beh[w])
            feats["M"].append(beh6(sp, prevs[w], tape))
            feats["S"].append(states[w])
            targets.append(beh[w + 1])
            owner.append(i)
    owner = np.array(owner)
    Y = np.stack(targets)
    X = {k: np.stack(v) for k, v in feats.items()}
    train = owner < CFG["N"] // 2
    test = ~train
    ysd = Y[train].std(0, ddof=1)
    ysd = np.where(ysd > 1e-12, ysd, 1.0)
    err = {}
    for k in ("P", "S", "M"):
        if k == "M":
            pred = ridge(X["M"][train], Y[train], X["M"][test])
        else:
            pred = ridge(X[k][train], Y[train], X[k][test])
        e = (((pred - Y[test]) / ysd) ** 2).mean(1)
        err[k] = np.array([e[owner[test] == o].mean() for o in sorted(set(owner[test]))])
    gS, gM = err["S"] - err["P"], err["M"] - err["P"]
    rng = np.random.default_rng(CFG["BOOT"] + 99999)
    n = len(gS)
    bs = [(gS[idx].mean(), gM[idx].mean()) for idx in (rng.integers(0, n, n) for _ in range(CFG["BOOTS"]))]
    lo = lambda j: float(np.percentile([b[j] for b in bs], 2.5))
    res = {"test": "C4", "n_test_lineages": n, "mean_error": {k: float(v.mean()) for k, v in err.items()},
           "gain_over_state_only": {"mean": float(gS.mean()), "ci_low": lo(0)},
           "gain_over_markov_surrogate": {"mean": float(gM.mean()), "ci_low": lo(1)}}
    res["verdict"] = "PASS" if (res["gain_over_state_only"]["ci_low"] > 0 and res["gain_over_markov_surrogate"]["ci_low"] > 0) else "FAIL"
    return res


# ---------------------------------------------------------------- gate

def rank_p(canon, vals):
    ge = sum(1 for v in vals if v >= canon - 1e-15)
    return (1 + ge) / (1 + len(vals)), ge


def cmd_gate(out):
    res = {}
    for name in ("C1", "C2", "C3", "C4"):
        path = os.path.join(out, name + ".json")
        res[name] = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
    c1n = [json.load(open(os.path.join(out, f), encoding="utf-8")) for f in sorted(os.listdir(out)) if f.startswith("C1null_shard")]
    c2n = [json.load(open(os.path.join(out, f), encoding="utf-8")) for f in sorted(os.listdir(out)) if f.startswith("C2null_shard")]
    summary = {}
    if c1n:
        rw = [r for s in c1n for r in s["rewires"]]
        cs = c1n[0]["canonical"]
        summary["C1_null"] = {"n_rewires": len(rw), "canonical": cs}
        for key in ("rate_sigma_0.2", "rate_drift_16"):
            p, ge = rank_p(cs[key], [r[key] for r in rw])
            summary["C1_null"][key] = {"rank_p": p, "n_rewires_at_or_above": ge,
                                       "rewire_mean": statistics.mean(r[key] for r in rw), "rewire_max": max(r[key] for r in rw)}
    if c2n and res["C2"]:
        rw = [r for s in c2n for r in s["rewires"]]
        cs = res["C2"]["canonical_subset"]["rate_recovered_by_changed_route"]
        p, ge = rank_p(cs, [r["rate_recovered_by_changed_route"] for r in rw])
        summary["C2_null"] = {"n_rewires": len(rw), "canonical_subset_rate": cs, "rank_p": p, "n_rewires_at_or_above": ge,
                              "rewire_mean": statistics.mean(r["rate_recovered_by_changed_route"] for r in rw),
                              "rewire_max": max(r["rate_recovered_by_changed_route"] for r in rw),
                              "rewire_merged_mean": statistics.mean(r["merged_fraction"] for r in rw),
                              "rewire_detour_mean": statistics.mean(r["mean_detour"] for r in rw)}
        c2 = res["C2"]
        c2["verdict"] = "PASS" if (c2.get("recovery_perm_p", 1.0) <= 0.01 and ge == 0 and cs > 0) else "FAIL"
    gate = {k: (v["verdict"] if v and "verdict" in v else None) for k, v in res.items()}
    write_json(os.path.join(out, "BLOCKC.json"), gate)
    write_json(os.path.join(out, "COMBINED.json"), {"results": res, "null": summary})
    L = ["# Block C result", ""]
    if res["C1"]:
        c = res["C1"]
        L += ["## C1 individuation", "", "- verdict: **{}**".format(c["verdict"]),
              "- re-identification across probe change {:.3f}; at state noise 0.2 {:.3f}; chance {:.4f}".format(c["rate_cross_probe"], c["rate_sigma_0.2"], c["chance"]),
              "- rates by noise level {}: {}".format(list(SIGMAS), ", ".join("{:.3f}".format(c["sigma"][str(s)]["rate"]) for s in SIGMAS)),
              "- rates by steps of continued life {}: {}".format(list(DRIFTS), ", ".join("{:.3f}".format(c["drift"][str(k)]["rate"]) for k in DRIFTS)),
              "- persistence half-life (steps): {}".format(c["half_life_steps"] if c["half_life_steps"] is not None else "beyond 128"), ""]
        if "C1_null" in summary:
            for key in ("rate_sigma_0.2", "rate_drift_16"):
                v = summary["C1_null"][key]
                L.append("- against {} degree-preserving rewires, {}: canonical {:.3f}, rewire mean {:.3f}, max {:.3f}, rank p {:.3f}".format(
                    summary["C1_null"]["n_rewires"], key, summary["C1_null"]["canonical"][key], v["rewire_mean"], v["rewire_max"], v["rank_p"]))
            L.append("")
    if res["C2"]:
        c = res["C2"]
        L += ["## C2 equifinality", "", "- verdict: **{}**".format(c["verdict"] if "verdict" in c else "pending collation"),
              "- lesioned lineages {} of {}; route changed in {:.3f}; identity recovered {:.3f} (chance {:.3f}; permutation p {:.4g}; unlesioned cross-probe baseline {:.3f}); recovered by a changed route {:.3f}".format(
                  c["n_lesioned"], c["n"], c["route_changed_fraction"], c["recovery_rate"], c.get("chance", 0.0), c.get("recovery_perm_p", float("nan")), c["unlesioned_cross_probe_rate"], c["rate_recovered_by_changed_route"]),
              "- paths re-merge in {:.3f}; mean detour {:.1f} steps".format(c["merged_fraction"], c["mean_detour"])]
        if "C2_null" in summary:
            v = summary["C2_null"]
            L.append("- against {} rewires on {} lineages: canonical {:.3f}, rewire mean {:.3f}, max {:.3f}, rank p {:.3f}".format(
                v["n_rewires"], c["canonical_subset"]["n"], v["canonical_subset_rate"], v["rewire_mean"], v["rewire_max"], v["rank_p"]))
        L.append("")
    if res["C3"]:
        c = res["C3"]
        L += ["## C3 transplant and ablation", "", "- verdict: **{}**".format(c["verdict"]),
              "- mean distance to donor orbit: {}".format(", ".join("{} {:.3f}".format(a, v) for a, v in c["mean_distance_to_donor_orbit"].items())),
              "- FULL closer than SCRAMBLED: mean {:.3f}, d_z {:.3f}, p {:.6g}".format(c["full_beats_scrambled"]["mean"], c["full_beats_scrambled"]["d_z"], c["full_beats_scrambled"]["p"]),
              "- ablation (BOTH_ABL) farther than FULL: mean {:.3f}, d_z {:.3f}, p {:.6g}".format(c["ablation_removes_effect"]["mean"], c["ablation_removes_effect"]["d_z"], c["ablation_removes_effect"]["p"])]
        for k, v in c["descriptive"].items():
            L.append("- {}: mean {:.3f}, d_z {:.3f}, p {:.3g} (descriptive)".format(k, v["mean"], v["d_z"], v["p"]))
        L.append("")
    if res["C4"]:
        c = res["C4"]
        L += ["## C4 anticipation", "", "- verdict: **{}**".format(c["verdict"]),
              "- mean standardised error: {}".format(", ".join("{} {:.3f}".format(k, v) for k, v in c["mean_error"].items())),
              "- gain over state-only baseline {:.4f} (95% interval lower bound {:.4f}); over Markov surrogate {:.4f} (lower bound {:.4f})".format(
                  c["gain_over_state_only"]["mean"], c["gain_over_state_only"]["ci_low"], c["gain_over_markov_surrogate"]["mean"], c["gain_over_markov_surrogate"]["ci_low"]), ""]
    L += ["No result is repaired by a second run on different seeds."]
    with open(os.path.join(out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(json.dumps(gate, indent=2, sort_keys=True))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=["c1", "c1null", "c2", "c2null", "c3", "c4", "gate"])
    ap.add_argument("--out", default="experiments/block_c/results")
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
    if a.test == "c1":
        res, name = run_c1(CFG["N"]), "C1.json"
    elif a.test == "c1null":
        res, name = run_c1null(a.shard, a.shards), "C1null_shard{}.json".format(a.shard)
    elif a.test == "c2":
        res, name = run_c2(), "C2.json"
    elif a.test == "c2null":
        res, name = run_c2null(a.shard, a.shards), "C2null_shard{}.json".format(a.shard)
    elif a.test == "c3":
        res, name = run_c3(), "C3.json"
    else:
        res, name = run_c4(), "C4.json"
    res["meta"] = {"smoke": a.smoke, "runner_sha256": sha256_file(os.path.abspath(__file__)),
                   "registration_sha256": sha256_file(os.path.join(ROOT, "experiments/block_c/REGISTRATION.md")),
                   "python": sys.version.split()[0], "numpy": np.__version__}
    write_json(os.path.join(out, name), res)
    print(json.dumps({k: res[k] for k in res if k in ("test", "verdict", "n", "rate_cross_probe", "half_life_steps",
                                                      "rate_recovered_by_changed_route", "p_c3")}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
