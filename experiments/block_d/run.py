#!/usr/bin/env python3
"""Block D (computational part): D1 convention formation, D2 re-encounter, D4 closed against yoked coupling.

D3 (blinded matching of readings) needs independent judges and is registered separately.
Registration: experiments/block_d/REGISTRATION.md. Frozen runners are loaded unchanged.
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

from DynamicNumogram import DynamicNumogramProcess, IntegratedMemorySystem, edge_set  # noqa: E402


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


p317 = load_module("p317_frozen_bd", "experiments/p317/run.py")
wt1 = load_module("warp_t1_frozen_bd", "experiments/warp_t1/run.py")
wt2 = load_module("warp_t2_frozen_bd", "experiments/warp_t2/run.py")

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
    "experiments/warp_t1/run.py": "e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819",
    "experiments/warp_t2/run.py": "39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd",
}

KEYS = wt2.WINDOW_KEYS
K_CLASSES = 4
PACKET_SLOTS = 8
GAP = 8
EPOCH_PACKETS = 16
FAMILY_ALPHA = 0.05 / 6.0
DZ_MIN = 0.25
DELAYS = (0, 15, 30, 60, 90)

REG = dict(SESSIONS=192, EPOCHS=8, PACKET_SEED=3990000, SESSION=3991000, DONOR=3992000, REWIRE=3993000,
           OPERATOR=3994000, SHUFFLE=3995000, PERM=3996000, PROBE=3997000, N_DONORS=96, DRAWS=50000, PERMS=2000)
SMOKE = dict(SESSIONS=6, EPOCHS=3, PACKET_SEED=3999000, SESSION=3999100, DONOR=3999200, REWIRE=3999300,
             OPERATOR=3999400, SHUFFLE=3999500, PERM=3999600, PROBE=3999700, N_DONORS=10, DRAWS=200, PERMS=100)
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


def d_z(xs):
    sd = statistics.stdev(xs) if len(xs) > 1 else 0.0
    return statistics.mean(xs) / sd if sd > 1e-12 else 0.0


# ---------------------------------------------------------------- packets

def make_packets():
    edges = edge_set(p317.clone_gates())
    starts = [1, 2, 5, 8]
    packets, used = [], []
    for k in range(K_CLASSES):
        for attempt in range(10000):
            rng = random.Random(CFG["PACKET_SEED"] + 1000 * k + attempt)
            walk = [starts[k]]
            while len(walk) < PACKET_SLOTS - 2:
                opts = sorted(t for (s, t) in edges if s == walk[-1] and t != s)
                walk.append(rng.choice(opts))
            if len(set(walk)) >= 4 and sorted(walk) not in used:
                used.append(sorted(walk))
                break
        silent = {k, k + 4}
        it = iter(walk)
        packets.append([None if i in silent else next(it) for i in range(PACKET_SLOTS)])
    return packets


def rec_step(p, sym):
    out = p.step(None if sym is None else int(sym))
    r = p.memory.read_memory_bias()
    acts = [float(p.zones[i]["activation"]) for i in range(10)]
    total = sum(acts)
    return {"zone": int(p.current_zone), "edge": (int(out["from_zone"]), int(out["to_zone"])),
            "bias_mag": statistics.mean(abs(float(x)) for x in r.bias_vector),
            "activation_hhi": sum((x / total) ** 2 for x in acts) if total else 0.0,
            "hysteresis": float(r.hysteresis_tension), "strain_mass": sum(float(x) for x in p.memory.zone_strain_history)}


def present(p, packet):
    recs = [rec_step(p, s) for s in packet] + [rec_step(p, None) for _ in range(GAP)]
    m = wt2.window_metrics(recs, [s for s in packet if s is not None], 0, len(recs))
    return np.array([float(m[k]) for k in KEYS])


class Operator:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.vecs, self.labels = [], []

    def decode(self):
        if not self.vecs:
            return self.rng.randrange(K_CLASSES)
        X = np.stack(self.vecs)
        y = np.array(self.labels)
        seen = sorted(set(self.labels))
        if len(seen) < K_CLASSES:
            return self.rng.choice([c for c in range(K_CLASSES) if c not in seen])
        s = X.std(axis=0)
        s = np.where(s > 1e-12, s, np.inf)
        cent = np.stack([X[y == c].mean(axis=0) for c in range(K_CLASSES)])
        return cent, s

    def predict(self, v):
        d = self.decode()
        if isinstance(d, int):
            return d
        cent, s = d
        return int(((((cent - v) / s) ** 2).sum(axis=1)).argmin())

    def learn(self, v, c):
        self.vecs.append(v)
        self.labels.append(c)


def new_process(seed, mode, gates):
    return DynamicNumogramProcess(gates=gates, current_zone=seed % 10)


def reset_memory(p):
    p.memory = IntegratedMemorySystem()
    p.deformation_tensor = [0.1] * 10


def epoch_rates(first_flags, epochs):
    return [float(np.mean(first_flags[e * EPOCH_PACKETS:(e + 1) * EPOCH_PACKETS])) for e in range(epochs)]


def closed_session(i, mode, gates):
    seed = CFG["SESSION"] + i
    packets = make_packets()
    p = new_process(seed, mode, gates)
    op = Operator(CFG["OPERATOR"] + i)
    stream, first_ok = [], []
    n_first = CFG["EPOCHS"] * EPOCH_PACKETS
    cls = 0
    while len(first_ok) < n_first:
        c = cls % K_CLASSES
        cls += 1
        for attempt in range(2):
            v = present(p, packets[c])
            if mode == "memoryless":
                reset_memory(p)
            pred = op.predict(v)
            op.learn(v, c)
            stream.append({"c": c, "first": attempt == 0})
            if attempt == 0:
                first_ok.append(pred == c)
            if pred == c:
                break
    return stream, first_ok


def replay_session(i, stream, shuffled):
    seed = CFG["SESSION"] + i
    packets = make_packets()
    p = DynamicNumogramProcess(current_zone=(seed + 5) % 10)
    op = Operator(CFG["OPERATOR"] + i)
    order = list(range(len(stream)))
    if shuffled:
        random.Random(CFG["SHUFFLE"] + i).shuffle(order)
    first_ok = []
    for idx in order:
        c = stream[idx]["c"]
        v = present(p, packets[c])
        pred = op.predict(v)
        op.learn(v, c)
        if stream[idx]["first"]:
            first_ok.append(pred == c)
    return first_ok


def run_d1(condition, shard, shards):
    out = {"test": "D1_shard", "condition": condition, "shard": shard, "sessions": []}
    for i in range(CFG["SESSIONS"]):
        if i % shards != shard:
            continue
        gates = p317.rewired_gates(CFG["REWIRE"] + (i % 24)) if condition == "rewired" else None
        mode = "memoryless" if condition == "memoryless" else "canonical"
        stream, first_ok = closed_session(i, mode, gates)
        row = {"i": i, "closed": epoch_rates(first_ok, CFG["EPOCHS"])}
        if condition == "canonical":
            row["yoked"] = epoch_rates(replay_session(i, stream, False), CFG["EPOCHS"])
            row["shuffled"] = epoch_rates(replay_session(i, stream, True), CFG["EPOCHS"])
            row["n_packets"] = len(stream)
        out["sessions"].append(row)
    return out


# ---------------------------------------------------------------- D2

def develop(seed, shuffled):
    dev, _ = p317.make_tapes(seed)
    tape = list(dev)
    if shuffled:
        random.Random(CFG["SHUFFLE"] + 77 + seed).shuffle(tape)
    p = DynamicNumogramProcess(current_zone=seed % 10)
    for s in tape:
        p.step(int(s))
    return p


def host_signature(donor, start_zone, delay, probes):
    host = DynamicNumogramProcess(current_zone=start_zone)
    host.memory = copy.deepcopy(donor.memory)
    host.deformation_tensor = list(donor.deformation_tensor)
    for _ in range(delay):
        host.step(None)
    sig = []
    for pr in probes:
        r = wt2.run_release(copy.deepcopy(host), pr)
        sig += [float(r["early"][k]) for k in KEYS] + [float(r["late"][k]) for k in KEYS]
    return np.array(sig)


def reid(R, Q):
    s = R.std(axis=0, ddof=1)
    s = np.where(s > 1e-12, s, np.inf)
    R = R - R.mean(axis=0)
    Q = Q - Q.mean(axis=0)
    d = (((Q[:, None, :] - R[None, :, :]) / s) ** 2).sum(-1)
    return d.argmin(1) == np.arange(len(R))


def run_d2():
    probes = [p317.sample_markov_tape(p317.transition_matrix((CFG["PROBE"] + j) * 17 + 5), (CFG["PROBE"] + j) * 31 + 9, 64)
              for j in range(2)]
    n = CFG["N_DONORS"]
    res = {"test": "D2", "n": n, "chance": 1.0 / n, "delays": list(DELAYS)}
    corr = {}
    for kind, shuffled in (("pattern", False), ("control", True)):
        donors = [develop(CFG["DONOR"] + i, shuffled) for i in range(n)]
        R = np.stack([host_signature(d, 0, 0, probes) for d in donors])
        corr[kind] = {}
        for delay in DELAYS:
            Q = np.stack([host_signature(d, 5, delay, probes) for d in donors])
            corr[kind][delay] = reid(R, Q)
    rng = np.random.default_rng(CFG["PERM"])
    res["by_delay"] = {}
    for delay in DELAYS:
        c = corr["pattern"][delay]
        k = corr["control"][delay]
        diffs = (c.astype(float) - k.astype(float)).tolist()
        wt2.DRAWS = CFG["DRAWS"]
        ge = 0
        for _ in range(CFG["PERMS"]):
            ge += (rng.permutation(n) == np.arange(n)).mean() >= c.mean() - 1e-12
        res["by_delay"][str(delay)] = {"pattern_accuracy": float(c.mean()), "control_accuracy": float(k.mean()),
                                       "perm_p_pattern": (1 + ge) / (1 + CFG["PERMS"]),
                                       "paired_p_pattern_over_control": wt2.signflip_p(diffs, CFG["PERM"] + 50 + delay, False)}
    use = [d for d in DELAYS if d != 60]
    pooled = []
    for i in range(n):
        pooled.append(statistics.mean(float(corr["pattern"][d][i]) - float(corr["control"][d][i]) for d in use))
    res["pooled_excess_over_control_excluding_60"] = {"mean": statistics.mean(pooled), "d_z": d_z(pooled),
                                                      "p": wt2.signflip_p(pooled, CFG["PERM"] + 999, False)}
    ok = all(res["by_delay"][str(d)]["perm_p_pattern"] <= 0.01 for d in use) and res["pooled_excess_over_control_excluding_60"]["p"] <= 0.01
    res["verdict"] = "PASS" if ok else "FAIL"
    return res


# ---------------------------------------------------------------- gate

def cmd_gate(out):
    shards = {}
    for f in sorted(os.listdir(out)):
        if f.startswith("D1_") and f.endswith(".json"):
            d = json.load(open(os.path.join(out, f), encoding="utf-8"))
            shards.setdefault(d["condition"], []).extend(d["sessions"])
    res = {"D2": json.load(open(os.path.join(out, "D2.json"), encoding="utf-8")) if os.path.exists(os.path.join(out, "D2.json")) else None}
    wt2.DRAWS = CFG["DRAWS"]
    E = CFG["EPOCHS"]
    third = max(1, E // 3)

    def by_i(cond):
        return {r["i"]: r for r in shards.get(cond, [])}

    can, mem, rew = by_i("canonical"), by_i("memoryless"), by_i("rewired")
    ids = sorted(set(can) & set(mem) & set(rew))
    late = lambda rates: float(np.mean(rates[-third:]))
    early = lambda rates: float(np.mean(rates[:2]))
    summary = {}
    if ids:
        rise = [late(can[i]["closed"]) - early(can[i]["closed"]) for i in ids]
        vm = [late(can[i]["closed"]) - late(mem[i]["closed"]) for i in ids]
        vr = [late(can[i]["closed"]) - late(rew[i]["closed"]) for i in ids]
        tests = {}
        for name, xs, off in (("rise_across_epochs", rise, 1), ("canonical_over_memoryless", vm, 2), ("canonical_over_rewired", vr, 3)):
            p = wt2.signflip_p(xs, CFG["PERM"] + 600 + off, False)
            tests[name] = {"mean": statistics.mean(xs), "d_z": d_z(xs), "p": p,
                           "ok": p <= FAMILY_ALPHA and statistics.mean(xs) > 0 and d_z(xs) >= DZ_MIN}
        mean_curve = {c: [float(np.mean([r["closed"][e] for r in rows.values()])) for e in range(E)]
                      for c, rows in (("canonical", can), ("memoryless", mem), ("rewired", rew))}
        d1 = {"n_sessions": len(ids), "chance": 1.0 / K_CLASSES, "tests": tests, "mean_success_by_epoch": mean_curve,
              "p_d1": max(t["p"] for t in tests.values()),
              "verdict": "PASS" if all(t["ok"] for t in tests.values()) else "FAIL"}
        yk = [late(can[i]["closed"]) - late(can[i]["yoked"]) for i in ids]
        sh = [late(can[i]["yoked"]) - late(can[i]["shuffled"]) for i in ids]
        py = wt2.signflip_p(yk, CFG["PERM"] + 700, False)
        d4 = {"n_sessions": len(ids), "closed_late": float(np.mean([late(can[i]["closed"]) for i in ids])),
              "yoked_late": float(np.mean([late(can[i]["yoked"]) for i in ids])),
              "shuffled_late": float(np.mean([late(can[i]["shuffled"]) for i in ids])),
              "closed_minus_yoked": {"mean": statistics.mean(yk), "d_z": d_z(yk), "p": py},
              "yoked_minus_shuffled_descriptive": {"mean": statistics.mean(sh), "d_z": d_z(sh)},
              "p_d4": py, "family_alpha": FAMILY_ALPHA,
              "verdict": "PASS" if (py <= FAMILY_ALPHA and statistics.mean(yk) > 0 and d_z(yk) >= DZ_MIN) else "FAIL"}
        summary["D1"], summary["D4"] = d1, d4
    gate = {"D1": summary.get("D1", {}).get("verdict"), "D2": res["D2"]["verdict"] if res["D2"] else None,
            "D4": summary.get("D4", {}).get("verdict")}
    write_json(os.path.join(out, "BLOCKD.json"), gate)
    write_json(os.path.join(out, "COMBINED.json"), {"D1_D4": summary, "D2": res["D2"]})
    L = ["# Block D result (computational part)", ""]
    if "D1" in summary:
        d1, d4 = summary["D1"], summary["D4"]
        L += ["## D1 convention formation", "", "- verdict: **{}**".format(d1["verdict"]),
              "- sessions {}; chance {:.2f}; mean first-attempt success by epoch:".format(d1["n_sessions"], d1["chance"])]
        for c, v in d1["mean_success_by_epoch"].items():
            L.append("  - {}: {}".format(c, ", ".join("{:.3f}".format(x) for x in v)))
        for k, t in d1["tests"].items():
            L.append("- {}: mean {:.4f}, d_z {:.3f}, p {:.6g}, criteria met: {}".format(k, t["mean"], t["d_z"], t["p"], t["ok"]))
        L += ["", "## D4 closed against yoked", "", "- verdict: **{}**".format(d4["verdict"]),
              "- final-third success: closed {:.3f}, yoked replay {:.3f}, shuffled-order replay {:.3f}".format(d4["closed_late"], d4["yoked_late"], d4["shuffled_late"]),
              "- closed minus yoked: mean {:.4f}, d_z {:.3f}, p {:.6g}".format(d4["closed_minus_yoked"]["mean"], d4["closed_minus_yoked"]["d_z"], d4["closed_minus_yoked"]["p"]), ""]
    if res["D2"]:
        d2 = res["D2"]
        L += ["## D2 re-encounter", "", "- verdict: **{}**".format(d2["verdict"]), "- donors {}; chance {:.4f}".format(d2["n"], d2["chance"])]
        for dly in d2["delays"]:
            v = d2["by_delay"][str(dly)]
            L.append("- delay {}{}: pattern {:.3f} (perm p {:.4g}), matched non-pattern {:.3f}, paired p {:.4g}".format(
                dly, " (analysed separately)" if dly == 60 else "", v["pattern_accuracy"], v["perm_p_pattern"], v["control_accuracy"], v["paired_p_pattern_over_control"]))
        v = d2["pooled_excess_over_control_excluding_60"]
        L += ["- pooled excess over control excluding delay 60: mean {:.4f}, d_z {:.3f}, p {:.4g}".format(v["mean"], v["d_z"], v["p"]), ""]
    L += ["No result is repaired by a second run on different seeds."]
    with open(os.path.join(out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(json.dumps(gate, indent=2, sort_keys=True))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=["d1", "d2", "gate"])
    ap.add_argument("--condition", choices=["canonical", "memoryless", "rewired"], default="canonical")
    ap.add_argument("--out", default="experiments/block_d/results")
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
    if a.test == "d1":
        res, name = run_d1(a.condition, a.shard, a.shards), "D1_{}_shard{}.json".format(a.condition, a.shard)
    else:
        res, name = run_d2(), "D2.json"
    res["meta"] = {"smoke": a.smoke, "runner_sha256": sha256_file(os.path.abspath(__file__)),
                   "registration_sha256": sha256_file(os.path.join(ROOT, "experiments/block_d/REGISTRATION.md")),
                   "python": sys.version.split()[0], "numpy": np.__version__}
    write_json(os.path.join(out, name), res)
    print(json.dumps({k: res[k] for k in res if k in ("test", "verdict", "condition")}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
