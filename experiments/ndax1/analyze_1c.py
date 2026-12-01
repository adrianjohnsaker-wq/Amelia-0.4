#!/usr/bin/env python3
"""Stage 1c pre-registered analysis (REGISTRATION_1c.md). Usage: analyze_1c.py runs.jsonl out.json"""
import json, sys
import numpy as np
import pandas as pd
from scipy import stats

B, P = 10000, 10000
rng = np.random.default_rng(20260103)
LEVELS = ["moderate", "act_strict", "act_lax", "aff_strict", "aff_lax"]
CONTRASTS = ["act_strict", "act_lax", "aff_strict", "aff_lax"]

df = pd.read_json(sys.argv[1], lines=True)
ia = df.pivot_table(index="seed", columns=["core", "viab_level"], values="ia_count", aggfunc="sum")
ac = df.pivot_table(index="seed", columns=["core", "viab_level"], values="accepts", aggfunc="sum")
seeds = ia.index.to_numpy()
yld = ia / ac                                   # per-seed, per-cell yield
C = {L: np.log(yld[("true", L)] / yld[("shuffled", L)]).to_numpy() for L in LEVELS}  # per-seed log ratio


def boot_mean_ci(x):
    idx = rng.integers(0, len(x), size=(B, len(x)))
    m = x[idx].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def signflip_p(x):
    signs = rng.choice([-1.0, 1.0], size=(P, len(x)))
    null = np.abs((signs * x).mean(axis=1))
    return float((np.sum(null >= abs(x.mean()) - 1e-12) + 1) / (P + 1))


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj.tolist()


out = {"n_seeds": int(len(seeds))}
# Per-arm true/shuffled ratio with bootstrap CI (descriptive; prediction checks)
out["per_arm_true_over_shuffled"] = {}
for L in LEVELS:
    out["per_arm_true_over_shuffled"][L] = {
        "ratio": float(np.exp(C[L].mean())),
        "ci95": [float(np.exp(v)) for v in boot_mean_ci(C[L])],
        "yield_true": float(ia[("true", L)].sum() / ac[("true", L)].sum()),
        "yield_shuffled": float(ia[("shuffled", L)].sum() / ac[("shuffled", L)].sum()),
    }

# Key interaction contrasts I_L = C_L - C_moderate
I = {L: C[L] - C["moderate"] for L in CONTRASTS}
ps = [signflip_p(I[L]) for L in CONTRASTS]
adj = holm(ps)
out["interaction_contrasts"] = {}
for L, p, a in zip(CONTRASTS, ps, adj):
    out["interaction_contrasts"][L] = {
        "mean_I": float(I[L].mean()), "ci95": boot_mean_ci(I[L]),
        "perm_p": p, "holm_p": a,
        "predicted_direction": "positive (true > shuffled at strict)" if "strict" in L else "zero",
    }

# Key test verdict: both strict contrasts Holm p < 0.05 in predicted (positive) direction
strict_ok = all(out["interaction_contrasts"][L]["holm_p"] < 0.05
                and out["interaction_contrasts"][L]["mean_I"] > 0
                for L in ["act_strict", "aff_strict"])
out["key_test_verdict"] = "PASS" if strict_ok else "FAIL"

# Lax / moderate predictions: CI for true/shuffled ratio includes 1
out["lax_moderate_prediction"] = {
    L: ("confirmed" if out["per_arm_true_over_shuffled"][L]["ci95"][0] <= 1 <= out["per_arm_true_over_shuffled"][L]["ci95"][1]
        else "departure")
    for L in ["moderate", "act_lax", "aff_lax"]}

# Internal check: aff_lax must equal moderate exactly (every pair already passes)
a = yld[("true", "aff_lax")].to_numpy(); m = yld[("true", "moderate")].to_numpy()
out["aff_lax_identity_check"] = {"max_abs_diff_true_yield": float(np.max(np.abs(a - m))),
                                 "identical": bool(np.allclose(a, m, rtol=0, atol=0))}

# Acceptance is unchanged across arms (must hold for the rate-model baseline)
out["accepts_identical_across_arms_within_core"] = {
    core: bool(all(np.array_equal(ac[(core, "moderate")].to_numpy(), ac[(core, L)].to_numpy())
                   for L in LEVELS)) for core in ["true", "shuffled"]}

# Per-axis pass rates
pa = df.groupby("viab_level")[["frac_pass_act", "frac_pass_aff"]].mean().round(4)
out["pass_rates"] = pa.to_dict(orient="index")

json.dump(out, open(sys.argv[2], "w"), indent=2)
print(json.dumps({k: out[k] for k in ["key_test_verdict", "lax_moderate_prediction",
                                       "aff_lax_identity_check", "accepts_identical_across_arms_within_core"]}, indent=2))
