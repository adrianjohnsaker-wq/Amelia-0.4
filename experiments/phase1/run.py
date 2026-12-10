#!/usr/bin/env python3
"""Phase 1 wrapper: A1 (P3.20 replication), A2 (WARP-T2 replication), A4 (instrument audit).

Loads the frozen runners unchanged and overrides only module-level seed constants
(and, in --smoke mode only, sizes). Decision rules are those of the frozen runners.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
for _p in (ROOT, os.path.join(ROOT, "experiments", "p316")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

FROZEN = {
    "FullNumogram.py": "b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8",
    "experiments/p316/DynamicNumogram.py": "ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6",
    "experiments/p317/run.py": "1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3",
    "experiments/p320/run.py": "1a9fd4c751dfb0188149a6adf241a993ddad9bb70a0b97a7ebba1965fdf4cb26",
    "experiments/warp_t1/run.py": "e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819",
    "experiments/warp_t2/run.py": "39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd",
}

A1_RUNNER = "experiments/p320/run.py"
A2_RUNNER = "experiments/warp_t2/run.py"

A1_SEEDS = {"LINEAGE_BASE": 3910000, "DONOR_SEED": 3914000, "PROBE_BASE": 3915000,
            "REWIRE_BASE": 3916000, "PERM_BASE": 3917000}
A2_SEEDS = {"SEED_BASE": 3920000, "PROBE_BASE": 3925000, "PERM_BASE": 3927000}

# Smoke mode: unregistered seeds and reduced sizes. Never data.
A1_SMOKE = {"LINEAGE_BASE": 3999000, "DONOR_SEED": 3999400, "PROBE_BASE": 3999500,
            "REWIRE_BASE": 3999600, "PERM_BASE": 3999700,
            "N": 6, "PROBE_COUNT": 6, "HALF": 3, "REWIRE_COUNT": 2, "DRAWS": 200}
A2_SMOKE = {"SEED_BASE": 3999100, "PROBE_BASE": 3999800, "PERM_BASE": 3999900,
            "N": 8, "DRAWS": 200}

CAL_SEED_BASE = 3930000
CAL_DRAWS = 999
CAL_N_PAIRS = 96
CAL_NULL_REPS = 300
CAL_POWER_REPS = 100
CAL_SHIFT_SD = 0.3
CAL_FPR_MAX = 0.03
CAL_POWER_MIN = 0.80


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def canon(obj, drop=()):
    d = json.loads(json.dumps(obj))
    for k in drop:
        d.pop(k, None)
    return json.dumps(d, sort_keys=True, separators=(",", ":"))


def digest(obj, drop=()):
    return hashlib.sha256(canon(obj, drop).encode("utf-8")).hexdigest()


def load_module(name, rel_path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def run_frozen(runner_rel, out_dir, overrides, tag):
    mod = load_module("frozen_" + tag, runner_rel)
    for key, value in overrides.items():
        if not hasattr(mod, key):
            raise AttributeError("{} has no constant {}".format(runner_rel, key))
        setattr(mod, key, value)
    os.makedirs(out_dir, exist_ok=True)
    argv = sys.argv
    sys.argv = [runner_rel, "--out", out_dir]
    try:
        rc = mod.main()
    finally:
        sys.argv = argv
    if rc not in (0, None):
        raise RuntimeError("{} returned {}".format(runner_rel, rc))
    with open(os.path.join(out_dir, "summary.json"), encoding="utf-8") as f:
        return json.load(f)


def decide_a1(s):
    g = bool(s["primary_geometry"]["held"])
    t = bool(s["pfm_transfer"]["held"])
    verdict = "PASS" if (g and t) else ("PARTIAL" if (g or t) else "FAIL")
    return {
        "verdict": verdict,
        "developmental_geometry_reconfigured": g,
        "mature_pfm_transfer": t,
        "canonical_address_privilege_descriptive": bool(s["canonical_efficacy"]["held"]),
        "multivariate_p": s["primary_geometry"]["multivariate"]["p"],
        "surviving_components": s["primary_geometry"]["surviving_components"],
        "transfer_A": s["pfm_transfer"]["A"],
        "transfer_B": s["pfm_transfer"]["B"],
        "canonical_score": s["canonical_efficacy"]["canonical_score"],
        "canonical_rank_p": s["canonical_efficacy"]["rank_p"],
    }


def decide_a2(s):
    valid = bool(s["topology_validity"]["valid"])
    portable = bool(s["portable"]["held"])
    pfm = bool(s["carriage"]["pfm"]["held"])
    if not valid:
        verdict = "INVALID"
    elif portable and pfm:
        verdict = "PASS"
    elif portable:
        verdict = "PARTIAL"
    else:
        verdict = "FAIL"
    return {
        "verdict": verdict,
        "topology_only_valid": valid,
        "portable_transformation": portable,
        "pfm_carriage": pfm,
        "passage_beyond_entry_reported": bool(s["passage_beyond_entry"]["held"]),
        "tensor_carriage_reported": bool(s["carriage"]["tensor"]["held"]),
        "eligible_lineages": s["eligible_lineages"],
        "matched_lineages": s["matched_lineages"],
        "warp_vs_baseline_p": s["portable"]["warp_vs_baseline"]["p"],
        "warp_vs_nonwarp_p": s["portable"]["warp_vs_nonwarp"]["p"],
        "pfm_advantage": s["carriage"]["pfm"]["mean_advantage"],
        "tensor_advantage": s["carriage"]["tensor"]["mean_advantage"],
    }


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)


def cmd_a1(args):
    overrides = dict(A1_SMOKE if args.smoke else A1_SEEDS)
    out = os.path.join(args.out, "a1_raw")
    s = run_frozen(A1_RUNNER, out, overrides, "a1")
    res = {"test": "A1", "smoke": args.smoke, "seeds": overrides, "decision": decide_a1(s),
           "science_digest": digest(s, ("provenance",)), "summary_sha256": sha256_file(os.path.join(out, "summary.json"))}
    write_json(os.path.join(args.out, "A1.json"), res)
    print(json.dumps(res["decision"], indent=2, sort_keys=True))
    return 0


def cmd_a2(args):
    overrides = dict(A2_SMOKE if args.smoke else A2_SEEDS)
    out = os.path.join(args.out, "a2_raw")
    s = run_frozen(A2_RUNNER, out, overrides, "a2")
    res = {"test": "A2", "smoke": args.smoke, "seeds": overrides, "decision": decide_a2(s),
           "science_digest": digest(s, ("provenance",)), "summary_sha256": sha256_file(os.path.join(out, "summary.json"))}
    write_json(os.path.join(args.out, "A2.json"), res)
    print(json.dumps(res["decision"], indent=2, sort_keys=True))
    return 0


def synthetic_pairs(rng, n, keys, shift_sd):
    """Pairs of 4-component vectors with a shared factor (corr 0.5); optional planted shift on `left`."""
    left, right = [], []
    for _ in range(n):
        fl, fr = rng.gauss(0, 1), rng.gauss(0, 1)
        l = {k: (0.5 ** 0.5) * fl + (0.5 ** 0.5) * rng.gauss(0, 1) + shift_sd for k in keys}
        r = {k: (0.5 ** 0.5) * fr + (0.5 ** 0.5) * rng.gauss(0, 1) for k in keys}
        left.append(l)
        right.append(r)
    return left, right


def conjunction(res):
    return res["p"] <= 0.01 and any(v["holm_p"] <= 0.05 for v in res["components"].values())


def calibration(null_reps, power_reps):
    mod = load_module("frozen_cal", A1_RUNNER)
    mod.DRAWS = CAL_DRAWS
    keys = mod.GEOM_KEYS
    null_p, null_conj = 0, 0
    for i in range(null_reps):
        rng = random.Random(CAL_SEED_BASE + i)
        l, r = synthetic_pairs(rng, CAL_N_PAIRS, keys, 0.0)
        res = mod.multivar(l, r, CAL_SEED_BASE + 100000 + i)
        null_p += res["p"] <= 0.01
        null_conj += conjunction(res)
    pw = 0
    for i in range(power_reps):
        rng = random.Random(CAL_SEED_BASE + 500000 + i)
        l, r = synthetic_pairs(rng, CAL_N_PAIRS, keys, CAL_SHIFT_SD)
        res = mod.multivar(l, r, CAL_SEED_BASE + 600000 + i)
        pw += conjunction(res)
    return {
        "null_reps": null_reps, "power_reps": power_reps, "draws": CAL_DRAWS,
        "fpr_p_le_0.01": null_p / max(1, null_reps),
        "fpr_conjunction": null_conj / max(1, null_reps),
        "power_conjunction_at_0.3sd": pw / max(1, power_reps),
        "pass": (null_p / max(1, null_reps) <= CAL_FPR_MAX and null_conj / max(1, null_reps) <= CAL_FPR_MAX
                 and pw / max(1, power_reps) >= CAL_POWER_MIN),
    }


def cmd_a4(args):
    hashes = {}
    for rel, expected in FROZEN.items():
        actual = sha256_file(os.path.join(ROOT, rel))
        hashes[rel] = {"expected": expected, "actual": actual, "ok": expected == actual}
    hashes_ok = all(v["ok"] for v in hashes.values())

    replay = {}
    if not args.smoke:
        for tag, rel, committed in (("p320", A1_RUNNER, "experiments/p320/results/summary.json"),
                                    ("warp_t2", A2_RUNNER, "experiments/warp_t2/results/summary.json")):
            with tempfile.TemporaryDirectory() as tmp:
                s = run_frozen(rel, os.path.join(tmp, tag), {}, "replay_" + tag)
            with open(os.path.join(ROOT, committed), encoding="utf-8") as f:
                c = json.load(f)
            d_new, d_old = digest(s, ("provenance",)), digest(c, ("provenance",))
            replay[tag] = {"committed_digest": d_old, "replay_digest": d_new, "identical": d_new == d_old}
    replay_ok = bool(replay) and all(v["identical"] for v in replay.values())

    cal = calibration(6 if args.smoke else CAL_NULL_REPS, 4 if args.smoke else CAL_POWER_REPS)
    verdict = "PASS" if (hashes_ok and replay_ok and cal["pass"] and not args.smoke) else ("SMOKE" if args.smoke else "FAIL")
    res = {"test": "A4", "smoke": args.smoke, "verdict": verdict, "frozen_hashes_ok": hashes_ok,
           "frozen_hashes": hashes, "replay": replay, "replay_ok": replay_ok, "calibration": cal,
           "python": sys.version.split()[0]}
    write_json(os.path.join(args.out, "A4.json"), res)
    print(json.dumps({k: res[k] for k in ("verdict", "frozen_hashes_ok", "replay_ok", "calibration", "python")}, indent=2, sort_keys=True))
    return 0


def cmd_gate(args):
    parts = {}
    for t in ("A1", "A2", "A4"):
        p = os.path.join(args.out, t + ".json")
        parts[t] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    a4 = parts["A4"]["verdict"] if parts["A4"] else "MISSING"
    a1 = parts["A1"]["decision"]["verdict"] if parts["A1"] else "MISSING"
    a2 = parts["A2"]["decision"]["verdict"] if parts["A2"] else "MISSING"
    block_b = a4 == "PASS" and a2 == "PASS"
    c3 = block_b and a1 == "PASS"
    gate = {"A1": a1, "A2": a2, "A4": a4, "block_B_may_proceed": block_b, "C3_may_proceed": c3}
    write_json(os.path.join(args.out, "GATE1.json"), gate)
    lines = ["# Phase 1 — Gate 1 result", "",
             "- A4 instrument audit: **{}**".format(a4),
             "- A1 P3.20 replication: **{}**".format(a1),
             "- A2 WARP-T2 replication: **{}**".format(a2),
             "- Block B may proceed: **{}**".format(block_b),
             "- C3 may proceed: **{}**".format(c3), ""]
    if parts["A1"]:
        d = parts["A1"]["decision"]
        lines += ["## A1 detail", "",
                  "- developmental geometry reconfigured: {} (multivariate p {:.6g}; survivors {})".format(
                      d["developmental_geometry_reconfigured"], d["multivariate_p"], d["surviving_components"]),
                  "- mature-PFM transfer: {} (half A advantage {:.6f}, p {:.6g}; half B advantage {:.6f}, p {:.6g})".format(
                      d["mature_pfm_transfer"], d["transfer_A"]["mean_advantage"], d["transfer_A"]["p_upper"],
                      d["transfer_B"]["mean_advantage"], d["transfer_B"]["p_upper"]),
                  "- canonical address-privilege (descriptive): {} (score {:.6f}, rank p {:.6f})".format(
                      d["canonical_address_privilege_descriptive"], d["canonical_score"], d["canonical_rank_p"]), ""]
    if parts["A2"]:
        d = parts["A2"]["decision"]
        lines += ["## A2 detail", "",
                  "- topology-only validity: {}".format(d["topology_only_valid"]),
                  "- portable transformation: {} (vs baseline p {:.6g}; vs non-Warp p {:.6g})".format(
                      d["portable_transformation"], d["warp_vs_baseline_p"], d["warp_vs_nonwarp_p"]),
                  "- PFM carriage: {} (advantage {:.6f})".format(d["pfm_carriage"], d["pfm_advantage"]),
                  "- passage beyond entry (reported): {}".format(d["passage_beyond_entry_reported"]),
                  "- tensor carriage (reported): {} (advantage {:.6f})".format(d["tensor_carriage_reported"], d["tensor_advantage"]),
                  "- eligible lineages: {}; matched: {}".format(d["eligible_lineages"], d["matched_lineages"]), ""]
    if parts["A4"]:
        a = parts["A4"]
        c = a["calibration"]
        lines += ["## A4 detail", "",
                  "- frozen hashes match: {}".format(a["frozen_hashes_ok"]),
                  "- replay identical to sealed results: {} ({})".format(
                      a["replay_ok"], ", ".join("{} {}".format(k, v["identical"]) for k, v in a["replay"].items())),
                  "- null calibration: FPR p<=0.01 {:.4f}; FPR conjunction {:.4f} ({} reps, {} draws)".format(
                      c["fpr_p_le_0.01"], c["fpr_conjunction"], c["null_reps"], c["draws"]),
                  "- planted detection at 0.3 SD: {:.3f} ({} reps)".format(c["power_conjunction_at_0.3sd"], c["power_reps"]),
                  "- Python {}".format(a["python"]), ""]
    lines += ["## Provenance", ""]
    for t in ("A1", "A2"):
        if parts[t]:
            lines.append("- {} science digest {}; summary SHA-256 {}".format(t, parts[t]["science_digest"], parts[t]["summary_sha256"]))
    lines += ["- registration SHA-256 {}".format(sha256_file(os.path.join(ROOT, "experiments/phase1/REGISTRATION.md"))),
              "- wrapper SHA-256 {}".format(sha256_file(os.path.abspath(__file__))), "",
              "No result here is repaired by a second run on different seeds."]
    with open(os.path.join(args.out, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps(gate, indent=2, sort_keys=True))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=["a1", "a2", "a4", "gate"])
    ap.add_argument("--out", default="experiments/phase1/results")
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    args.out = os.path.abspath(args.out)
    os.makedirs(args.out, exist_ok=True)
    return {"a1": cmd_a1, "a2": cmd_a2, "a4": cmd_a4, "gate": cmd_gate}[args.test](args)


if __name__ == "__main__":
    raise SystemExit(main())
