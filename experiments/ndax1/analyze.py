#!/usr/bin/env python3
"""NDAX-1 Stage 1 analysis. Pre-registered tests are in REGISTRATION.md.

Usage: python3 analyze.py results/runs.jsonl results/analysis.json
"""
import json
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
RNG = np.random.default_rng(20260101)
N_PERM = 10000
N_BOOT = 10000
ALPHA = 0.05

PRIMARY_ALPHA = 2.0
ACTIVE = "active|a%g|th1|true" % PRIMARY_ALPHA
CONTROLS = {"desire-off": "off|a0|th1|true",
            "deficit-only": "deficit|a0|th1|true",
            "random": "random|a0|th1|true"}
SHUF = "active|a%g|th1|shuffled" % PRIMARY_ALPHA
ABL = "active|a%g|th1|ablated" % PRIMARY_ALPHA


def paired(df, a, b, field):
    """Paired-by-seed differences a - b for `field`."""
    pa = df[df.cell == a].set_index("seed")[field]
    pb = df[df.cell == b].set_index("seed")[field]
    seeds = pa.index.intersection(pb.index)
    return pa.loc[seeds].to_numpy(float), pb.loc[seeds].to_numpy(float)


def sign_flip_p(d):
    obs = abs(d.mean())
    signs = RNG.choice([-1.0, 1.0], size=(N_PERM, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return float((np.sum(null >= obs - 1e-12) + 1) / (N_PERM + 1))


def boot_ci(d):
    idx = RNG.integers(0, len(d), size=(N_BOOT, len(d)))
    means = d[idx].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def compare(df, a, b, field):
    x, y = paired(df, a, b, field)
    d = x - y
    try:
        w_p = float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    except ValueError:
        w_p = 1.0
    return {"a": a, "b": b, "field": field, "n": int(len(d)),
            "mean_a": float(x.mean()), "mean_b": float(y.mean()),
            "mean_diff": float(d.mean()), "boot95": boot_ci(d),
            "perm_p": sign_flip_p(d), "wilcoxon_p": w_p}


def holm(pvals):
    order = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj.tolist()


def nb_irr(df, cells, covariate=None):
    """Negative-binomial GLM: ia_count ~ condition + seed (fixed block) [+ log accepts]."""
    sub = df[df.cell.isin(cells)].copy()
    sub["cond"] = pd.Categorical(sub.cell, categories=cells)
    sub["seed_f"] = sub.seed.astype(str)
    formula = "ia_count ~ C(cond, Treatment(reference=0)) + C(seed_f)"
    if covariate:
        sub["logacc"] = np.log(sub[covariate].astype(float))
        formula += " + logacc"
    model = smf.negativebinomial(formula, data=sub).fit(disp=0, maxiter=300)
    out = {}
    for name in model.params.index:
        if name.startswith("C(cond"):
            out[name] = {"irr": float(np.exp(model.params[name])),
                         "ci95": [float(np.exp(v)) for v in model.conf_int().loc[name]],
                         "p": float(model.pvalues[name])}
    if covariate:
        out["logacc"] = {"coef": float(model.params["logacc"]),
                         "p": float(model.pvalues["logacc"])}
    return out


def main(src, dst):
    df = pd.read_json(src, lines=True)
    res = {"n_rows": int(len(df)), "n_seeds": int(df.seed.nunique()),
           "n_cells": int(df.cell.nunique())}

    # --- descriptive table
    desc = df.groupby("cell").agg(
        ia_per_1e5=("ia_per_1e5", "mean"), ia_sd=("ia_per_1e5", "std"),
        accepts=("accepts", "mean"), novel=("novel", "mean"),
        viable_novel=("viable_novel", "mean"),
        ia_persist=("ia_mean_persist", "mean"),
        train_hits=("train_targets_hit", "mean"),
        transfer_gain=("transfer_gain", "mean"),
        gate_change=("gate_change_rate", "mean"),
        syz_coupling=("syzygy_coupling", "mean"),
        routing_H=("routing_entropy", "mean"),
        chrono=("chrono_diversity", "mean"),
        mean_p=("mean_p", "mean"),
        archive=("archive_size", "mean"))
    res["descriptive"] = desc.round(4).to_dict(orient="index")

    # --- H1: active (alpha=2, true core) vs each control on IA/1e5 (primary outcome)
    h1 = [compare(df, ACTIVE, c, "ia_per_1e5") for c in CONTROLS.values()]
    adj = holm([r["perm_p"] for r in h1])
    for r, a in zip(h1, adj):
        r["holm_perm_p"] = a
    res["H1_primary"] = {"names": list(CONTROLS.keys()), "tests": h1}
    res["H1_nb_model"] = nb_irr(df, [ACTIVE] + list(CONTROLS.values()))

    # --- H1 rate-matched secondary: adjust for accepted connections
    res["H1_rate_matched_nb"] = nb_irr(df, [ACTIVE] + list(CONTROLS.values()),
                                       covariate="accepts")

    # --- H2: true vs shuffled core (and vs ablated), all active alphas
    h2 = []
    for alpha in (1.0, 2.0, 4.0):
        h2.append(dict(alpha=alpha, **compare(df, "active|a%g|th1|true" % alpha,
                                             "active|a%g|th1|shuffled" % alpha,
                                             "ia_per_1e5")))
        h2.append(dict(alpha=alpha, **compare(df, "active|a%g|th1|true" % alpha,
                                             "active|a%g|th1|ablated" % alpha,
                                             "ia_per_1e5")))
    for r, a in zip(h2, holm([r["perm_p"] for r in h2])):
        r["holm_perm_p"] = a
    res["H2_core"] = h2

    # --- H3: positive desire vs deficit-only (alpha=2, true core)
    res["H3_pos_vs_deficit"] = compare(df, ACTIVE, CONTROLS["deficit-only"], "ia_per_1e5")

    # --- dose-response across alpha (true core): per-seed Spearman rho, sign-flip test
    piv = df[df.cell.isin(["active|a%g|th1|true" % a for a in (1.0, 2.0, 4.0)])]
    piv = piv.pivot_table(index="seed", columns="alpha", values="ia_per_1e5")
    rhos = []
    for _, row in piv.iterrows():
        r, _ = stats.spearmanr([1, 2, 4], row.values)
        rhos.append(r)
    rhos = np.array(rhos, dtype=float)
    rhos = rhos[~np.isnan(rhos)]
    res["dose_response"] = {"mean_rho": float(rhos.mean()) if len(rhos) else None,
                            "n": int(len(rhos)),
                            "perm_p": sign_flip_p(rhos) if len(rhos) else None}

    # --- H5 partial: transfer gain (unseen-target hits, trained minus fresh workspace)
    h5 = [compare(df, ACTIVE, c, "transfer_gain") for c in CONTROLS.values()]
    res["H5_transfer"] = h5

    # --- core-independence control: non-active controllers must not differ by core
    fields = ["accepts", "created", "novel", "viable_novel", "ia_count", "archive_size",
              "trained_unseen_hits", "fresh_unseen_hits", "train_targets_hit"]
    inv = {}
    for ctl in ("off", "deficit", "random"):
        bad = []
        for seed, g in df[df.controller == ctl].groupby("seed"):
            cores = g.set_index("core")
            for f in fields:
                if cores[f].nunique() > 1:
                    bad.append((int(seed), f))
        inv[ctl] = {"n_seed_field_mismatches": len(bad)}
    res["core_independence_control"] = inv

    # --- falsification verdicts (see REGISTRATION.md section 9)
    def verdict(passes):
        return "PASS" if passes else "FAIL"
    h1_ok = all(r["mean_diff"] > 0 and r["holm_perm_p"] < ALPHA for r in h1)
    h2_ok = all(r["mean_diff"] > 0 and r["perm_p"] < ALPHA
                for r in h2 if r["alpha"] == PRIMARY_ALPHA and r["b"] == SHUF)
    h3_ok = res["H3_pos_vs_deficit"]["mean_diff"] > 0 and res["H3_pos_vs_deficit"]["perm_p"] < ALPHA
    res["verdicts"] = {
        "H1_active_beats_all_controls_holm": verdict(h1_ok),
        "H2_true_beats_shuffled_alpha2": verdict(h2_ok),
        "H3_positive_beats_deficit_alpha2": verdict(h3_ok),
        "H5_transfer_gain_active_vs_controls": verdict(all(
            r["mean_diff"] > 0 and r["perm_p"] < ALPHA for r in h5)),
        "H4_not_tested_in_stage1": "requires volatile/stable ecologies (Stage 2)",
    }

    res["diversity_gate"] = {"min_distinct_feature_frac": float(df.distinct_feature_frac.min()),
                             "runs_below_0.5": int((df.distinct_feature_frac < 0.5).sum())}

    with open(dst, "w") as f:
        json.dump(res, f, indent=2, default=float)
    print(json.dumps(res["verdicts"], indent=2))
    print("H1:", [(r["b"], round(r["mean_diff"], 2), round(r["holm_perm_p"], 4)) for r in h1])
    print("H2:", [(r["alpha"], r["b"], round(r["mean_diff"], 2), round(r["perm_p"], 4)) for r in h2])
    print("H3:", round(res["H3_pos_vs_deficit"]["mean_diff"], 2), res["H3_pos_vs_deficit"]["perm_p"])
    print("dose:", res["dose_response"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
