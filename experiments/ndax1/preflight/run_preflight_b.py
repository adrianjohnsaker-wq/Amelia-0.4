"""Pre-flight B on the real NDAX-1 adapter: both cores, one seed, K steps.

Usage (from this directory):
  NDAX1_SRC=<checkout of 8debbeb7> python3 run_preflight_b.py [--seed 3000] [--K 20000] [--probe 100] [--out PREFLIGHT_B_RESULT.json]

Two runs per core: graded reward off, graded reward on (computed, logged, never given
to the controller). Pass per core iff hash and next-probe draws are identical.
"""
import argparse, json, math, time
import ndax_adapter as A
import ndax_preflight as H

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=3000)
ap.add_argument("--K", type=int, default=20000)
ap.add_argument("--probe", type=int, default=100)
ap.add_argument("--out", default="PREFLIGHT_B_RESULT.json")
args = ap.parse_args()


def feature_check(a):
    vals = [v for c in a.composites() for v in c["feature"]] + \
           [v for t in a.targets() for v in t["feature"]] + \
           [v for f in a.w.feats for v in f] + [v for row in a.w.WL + a.w.WR for v in row]
    bad = [v for v in vals if not (math.isfinite(v) and 0.0 <= v < 1.0)
           or (v == 0.0 and math.copysign(1.0, v) < 0)]
    return {"n_values": len(vals), "violations": len(bad), "min": min(vals), "max": max(vals)}


def run(core, graded):
    a = A.NDAX1Adapter(core)
    a.reset(args.seed)
    for _ in range(args.K):
        a.step(graded)
    return {"hash": H.substrate_hash(a), "draws": a.rng_draws(args.probe),
            "steps": a.t, "composites_created": a.w.created, "retired": a.w.n_retired,
            "accepts": a.w.accepts, "feature_check": feature_check(a), "graded_cov": dict(a.cov)}


out = {"seed": args.seed, "K": args.K, "probe": args.probe, "encoder": "A1+A2", "cores": {}}
t0 = time.time()
for core in ("true", "shuffled"):
    off = run(core, False)
    on = run(core, True)
    out["cores"][core] = {
        "hash_off": off["hash"], "hash_on": on["hash"],
        "hash_identical": off["hash"] == on["hash"],
        "next_draws_identical": off["draws"] == on["draws"],
        "pass": off["hash"] == on["hash"] and off["draws"] == on["draws"],
        "composites_created": on["composites_created"], "retired": on["retired"],
        "accepts": on["accepts"], "steps": on["steps"],
        "feature_check_off": off["feature_check"], "feature_check_on": on["feature_check"],
        "graded_coverage_on": on["graded_cov"],
    }
    print(core, "pass" if out["cores"][core]["pass"] else "FAIL",
          out["cores"][core]["hash_on"], out["cores"][core]["graded_coverage_on"], flush=True)
out["pass_both_cores"] = all(c["pass"] for c in out["cores"].values())
out["wall_seconds"] = round(time.time() - t0, 1)
json.dump(out, open(args.out, "w"), indent=1, sort_keys=True)
print("pass_both_cores", out["pass_both_cores"], "->", args.out)
