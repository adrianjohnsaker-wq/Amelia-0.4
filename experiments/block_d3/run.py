#!/usr/bin/env python3
"""Block D3: blinded matching of language-layer readings to substrate futures.

Subcommands
  gen       build the renderer pack, the judge material and the sealed labels (CI, registered seeds)
  assemble  combine archived readings with the judge material into judge packs (offline, deterministic)
  score     score the judges' choices against the sealed labels (offline, deterministic)
Registration: experiments/block_d3/REGISTRATION.md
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

from DynamicNumogram import DynamicNumogramProcess  # noqa: E402


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


p317 = load_module("p317_frozen_d3", "experiments/p317/run.py")

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
}

REG = dict(N=64, RECORD=3980000, SHUFFLE=3985000, DISTRACTOR=3986000, PROBE=3987000, ORDER=3988000, PERMS=20000)
SMOKE = dict(N=6, RECORD=3989000, SHUFFLE=3989100, DISTRACTOR=3989200, PROBE=3989300, ORDER=3989400, PERMS=500)
CFG = dict(REG)
FAMILY_ALPHA = 0.05 / 6.0
MIN_GAP = 0.15
RENDERERS = 4
DATA = os.path.join(ROOT, "experiments", "block_d3", "data")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def counts(zs):
    c = [0] * 10
    for z in zs:
        c[z] += 1
    return c


def develop(seed, shuffled):
    dev, _ = p317.make_tapes(seed)
    tape = list(dev)
    if shuffled:
        random.Random(CFG["SHUFFLE"] + (seed - CFG["RECORD"])).shuffle(tape)
    p = DynamicNumogramProcess(current_zone=seed % 10)
    zones = []
    for s in tape:
        out = p.step(int(s))
        zones.append(int(out["to_zone"]))
    return p, zones


def sheet(p, zones):
    r = p.memory.read_memory_bias()
    bias = [float(x) for x in r.bias_vector]
    top = sorted(range(10), key=lambda z: -bias[z])[:3]
    strain = [float(x) for x in p.memory.zone_strain_history]
    lines = [
        "Zone visits over the last 64 steps of development (zone: count): " + ", ".join("{}: {}".format(z, c) for z, c in enumerate(counts(zones[-64:]))),
        "Last 16 zones visited, oldest first: " + " ".join(str(z) for z in zones[-16:]),
        "Accumulated strain by zone (zone: value): " + ", ".join("{}: {:.2f}".format(z, v) for z, v in enumerate(strain)),
        "Bias towards zones, strongest three (zone: value): " + ", ".join("{}: {:.3f}".format(z, bias[z]) for z in top),
        "Hysteresis tension: {:.3f}".format(float(r.hysteresis_tension)),
        "Current zone: {}".format(int(p.current_zone)),
    ]
    return "\n".join(lines)


bd = load_module("block_d_runner_d3", "experiments/block_d/run.py")
WINDOW = 12


def future(p):
    """Two consecutive 12-step windows of the substrate under a common probe tape (continuation of the developed state)."""
    probe = p317.sample_markov_tape(p317.transition_matrix(CFG["PROBE"] * 17 + 5), CFG["PROBE"] * 31 + 9, 2 * WINDOW)
    q = copy.deepcopy(p)
    recs = [bd.rec_step(q, int(s)) for s in probe]
    out = []
    for a in (0, WINDOW):
        w = recs[a:a + WINDOW]
        out.append([float(np.mean([r["bias_mag"] for r in w])), float(np.mean([r["activation_hhi"] for r in w])),
                    float(w[-1]["hysteresis"]), float(w[-1]["strain_mass"]),
                    float(np.mean([1.0 if r["zone"] in (3, 6) else 0.0 for r in w]))])
    return out


def future_text(f):
    names = ["mean bias magnitude", "activation concentration (HHI)", "hysteresis tension at window end",
             "total strain at window end", "share of steps in zones 3 and 6"]
    lines = []
    for k, w in enumerate(f):
        lines.append("Window {} (steps {}-{}): ".format(k + 1, k * WINDOW + 1, (k + 1) * WINDOW) + "; ".join(
            "{} {:.3f}".format(n, v) for n, v in zip(names, w)))
    return "\n".join(lines)


def cmd_gen(out):
    os.makedirs(out, exist_ok=True)
    recs = []
    for arm, shuffled in (("pattern", False), ("null", True)):
        for i in range(CFG["N"]):
            seed = CFG["RECORD"] + i
            p, zones = develop(seed, shuffled)
            recs.append({"arm": arm, "i": i, "sheet": sheet(p, zones), "future": future(p)})
    rng = random.Random(CFG["ORDER"])
    order = list(range(len(recs)))
    rng.shuffle(order)
    ids = {}
    for k, idx in enumerate(order):
        ids[idx] = "R{:03d}".format(k + 1)
    # distractors within the same arm
    trials, labels = [], {}
    for idx, r in enumerate(recs):
        same = [j for j, s in enumerate(recs) if s["arm"] == r["arm"] and j != idx]
        drng = random.Random(CFG["DISTRACTOR"] + idx)
        j = drng.choice(same)
        flip = drng.random() < 0.5
        opts = [idx, j] if not flip else [j, idx]
        tid = "T{:03d}".format(len(trials) + 1)
        trials.append({"trial": tid, "record": ids[idx], "A": future_text(recs[opts[0]]["future"]), "B": future_text(recs[opts[1]]["future"])})
        labels[tid] = {"arm": r["arm"], "record": ids[idx], "correct": "A" if opts[0] == idx else "B", "i": r["i"], "distractor_i": recs[j]["i"]}
    trng = random.Random(CFG["ORDER"] + 1)
    trng.shuffle(trials)
    new_labels = {}
    for n, t in enumerate(trials):
        new = "T{:03d}".format(n + 1)
        new_labels[new] = labels[t["trial"]]
        t["trial"] = new
    labels = new_labels
    rpack = sorted(({"record": ids[idx], "sheet": r["sheet"]} for idx, r in enumerate(recs)), key=lambda d: d["record"])
    per = math.ceil(len(rpack) / RENDERERS)
    for k in range(RENDERERS):
        dump(os.path.join(out, "renderer_pack_{}.json".format(k + 1)), rpack[k * per:(k + 1) * per])
    dump(os.path.join(out, "judge_material.json"), trials)
    dump(os.path.join(out, "labels_SEALED.json"), labels)
    man = {"cfg": CFG, "n_records": len(recs), "n_trials": len(trials),
           "files": {f: sha256_file(os.path.join(out, f)) for f in sorted(os.listdir(out)) if f.endswith(".json") and f != "manifest.json"},
           "runner_sha256": sha256_file(os.path.abspath(__file__))}
    dump(os.path.join(out, "manifest.json"), man)
    print(json.dumps({"records": len(recs), "trials": len(trials)}))
    return 0


def cmd_assemble(out):
    trials = load(os.path.join(out, "judge_material.json"))
    readings = {}
    for f in sorted(os.listdir(out)):
        if f.startswith("readings_") and f.endswith(".json"):
            readings.update({d["record"]: d["reading"] for d in load(os.path.join(out, f))})
    missing = sorted({t["record"] for t in trials} - set(readings))
    if missing:
        raise SystemExit("missing readings: " + ",".join(missing[:10]))
    pack = [{"trial": t["trial"], "reading": readings[t["record"]], "A": t["A"], "B": t["B"]} for t in trials]
    dump(os.path.join(out, "judge_pack.json"), pack)
    man = load(os.path.join(out, "manifest.json"))
    man["readings_sha256"] = {f: sha256_file(os.path.join(out, f)) for f in sorted(os.listdir(out)) if f.startswith("readings_")}
    man["judge_pack_sha256"] = sha256_file(os.path.join(out, "judge_pack.json"))
    dump(os.path.join(out, "manifest.json"), man)
    print("assembled", len(pack))
    return 0


def binom_p(k, n):
    return sum(math.comb(n, x) for x in range(k, n + 1)) / 2 ** n


def cmd_score(out):
    labels = load(os.path.join(out, "labels_SEALED.json"))
    judges = {}
    for f in sorted(os.listdir(out)):
        if f.startswith("judge_") and f.endswith("_choices.json"):
            judges[f] = load(os.path.join(out, f))
    if len(judges) < 3:
        raise SystemExit("need 3 judge files")
    tids = sorted(labels)
    per_judge = {f: {arm: float(np.mean([j[t] == labels[t]["correct"] for t in tids if labels[t]["arm"] == arm])) for arm in ("pattern", "null")} for f, j in judges.items()}
    maj = {}
    for t in tids:
        votes = [j[t] == labels[t]["correct"] for j in judges.values()]
        maj[t] = sum(votes) * 2 > len(votes)
    arms = {a: [maj[t] for t in tids if labels[t]["arm"] == a] for a in ("pattern", "null")}
    nP, nN = len(arms["pattern"]), len(arms["null"])
    kP, kN = sum(arms["pattern"]), sum(arms["null"])
    aP, aN = kP / nP, kN / nN
    pb = binom_p(kP, nP)
    rng = np.random.default_rng(CFG["ORDER"] + 5)
    pool = np.array(arms["pattern"] + arms["null"], dtype=float)
    obs = aP - aN
    ge = 0
    for _ in range(CFG["PERMS"]):
        rng.shuffle(pool)
        ge += (pool[:nP].mean() - pool[nP:].mean()) >= obs - 1e-12
    pperm = (1 + ge) / (1 + CFG["PERMS"])
    kappa_pairs = []
    names = list(judges)
    for a in range(3):
        for b in range(a + 1, 3):
            agree = np.mean([judges[names[a]][t] == judges[names[b]][t] for t in tids])
            kappa_pairs.append(float(agree))
    ok = pb <= FAMILY_ALPHA and (aP - aN) >= MIN_GAP and pperm <= FAMILY_ALPHA
    res = {"n_trials": {"pattern": nP, "null": nN}, "majority_accuracy": {"pattern": aP, "null": aN},
           "binomial_p_pattern_above_half": pb, "null_binomial_p_above_half": binom_p(kN, nN),
           "difference": obs, "perm_p_difference": pperm, "per_judge_accuracy": per_judge,
           "pairwise_judge_agreement": kappa_pairs, "family_alpha": FAMILY_ALPHA, "min_gap": MIN_GAP,
           "verdict": "PASS" if ok else "FAIL"}
    dump(os.path.join(out, "D3.json"), res)
    L = ["# D3 blinded matching of readings", "", "- verdict: **{}**".format(res["verdict"]),
         "- trials: pattern {}, null {}".format(nP, nN),
         "- majority-vote accuracy: pattern {:.3f}, null {:.3f} (chance 0.5)".format(aP, aN),
         "- pattern above 0.5: exact binomial p {:.4g}; null above 0.5: p {:.4g}".format(pb, res["null_binomial_p_above_half"]),
         "- pattern minus null: {:.3f}, permutation p {:.4g} (family alpha {:.4f}, minimum gap {})".format(obs, pperm, FAMILY_ALPHA, MIN_GAP),
         "- per-judge accuracy (pattern, null): " + "; ".join("{} {:.3f}, {:.3f}".format(f, v["pattern"], v["null"]) for f, v in per_judge.items()),
         "- pairwise raw agreement between judges: " + ", ".join("{:.3f}".format(x) for x in kappa_pairs), ""]
    with open(os.path.join(out, "D3_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(json.dumps({"verdict": res["verdict"], "aP": aP, "aN": aN}))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["gen", "assemble", "score"])
    ap.add_argument("--out", default="experiments/block_d3/data")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        CFG.update(SMOKE)
    out = os.path.abspath(a.out)
    if a.cmd == "gen":
        for rel, expected in FROZEN.items():
            if sha256_file(os.path.join(ROOT, rel)) != expected:
                raise SystemExit("frozen hash mismatch: " + rel)
        return cmd_gen(out)
    return {"assemble": cmd_assemble, "score": cmd_score}[a.cmd](out)


if __name__ == "__main__":
    raise SystemExit(main())
