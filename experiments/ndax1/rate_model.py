#!/usr/bin/env python3
"""Stage 1b supplementary rate analysis (post-hoc, does not alter the sealed verdicts).

Model: IA ~ condition + offset(log accepts). Tests whether per-accepted-connection
yield differs by condition. Overdispersion check decides Poisson vs NB2.
Bootstrap (resampling seeds) gives CIs for pooled yield ratios and the true/shuffled
and true/ablated ratios.
Usage: python3 rate_model.py results/stage1b/runs.jsonl results/stage1b/rate_model.json
"""
import json, sys
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

REF = "active|a2|th1|true"
CONDS = ["off|a0|th1|true", "deficit|a0|th1|true", "random|a0|th1|true",
         "active|a1|th1|true", "active|a2|th1|true", "active|a4|th1|true",
         "active|a2|th1|shuffled", "active|a2|th1|ablated"]
B = 2000
rng = np.random.default_rng(20260102)

df = pd.read_json(sys.argv[1], lines=True)
df = df[df.cell.isin(CONDS)].copy()
df["cond"] = pd.Categorical(df.cell, categories=[REF] + [c for c in CONDS if c != REF])
df["off"] = np.log(df.accepts.astype(float))

pois = smf.glm("ia_count ~ C(cond)", data=df, family=sm.families.Poisson(),
               offset=df.off).fit()
disp = float(pois.pearson_chi2 / pois.df_resid)
out = {"overdispersion_pearson_chi2_over_df": disp}
if disp > 1.5:
    model = smf.negativebinomial("ia_count ~ C(cond)", data=df,
                                 exposure=df.accepts.astype(float)).fit(disp=0, maxiter=500)
    out["family"] = "negative binomial (exposure = accepts)"
else:
    model = pois
    out["family"] = "Poisson (exposure = accepts)"
out["coefficients"] = {}
for name in model.params.index:
    if name.startswith("C(cond)"):
        lvl = name.split("[T.")[1].rstrip("]")
        out["coefficients"][lvl] = {"yield_ratio_vs_ref": float(np.exp(model.params[name])),
                                    "p": float(model.pvalues[name])}

# Seed-bootstrap CIs on pooled yield ratios (sum IA / sum accepts per condition).
seeds = df.seed.unique()
piv_ia = df.pivot_table(index="seed", columns="cell", values="ia_count", aggfunc="sum")
piv_ac = df.pivot_table(index="seed", columns="cell", values="accepts", aggfunc="sum")
def ratio(sample, a, b):
    ia = piv_ia.loc[sample, a].sum(); ac = piv_ac.loc[sample, a].sum()
    ib = piv_ia.loc[sample, b].sum(); ab = piv_ac.loc[sample, b].sum()
    return (ia / ac) / (ib / ab)
out["pooled_yield"] = {c: float(piv_ia[c].sum() / piv_ac[c].sum()) for c in CONDS}
pairs = {"yield_vs_ref_off": ("off|a0|th1|true", REF),
         "yield_vs_ref_deficit": ("deficit|a0|th1|true", REF),
         "yield_vs_ref_random": ("random|a0|th1|true", REF),
         "yield_shuffled_vs_true": ("active|a2|th1|shuffled", REF),
         "yield_ablated_vs_true": ("active|a2|th1|ablated", REF)}
out["yield_ratios_bootstrap"] = {}
for k, (a, b) in pairs.items():
    point = ratio(list(seeds), a, b)
    boots = [ratio(list(rng.choice(seeds, size=len(seeds), replace=True)), a, b) for _ in range(B)]
    out["yield_ratios_bootstrap"][k] = {"ratio": float(point),
                                        "ci95": [float(np.percentile(boots, 2.5)),
                                                 float(np.percentile(boots, 97.5))]}
# Throughput ratio for the same pair (accepts), for the H2 ratio report.
out["accept_ratio_shuffled_vs_true"] = float(piv_ac["active|a2|th1|shuffled"].sum()
                                              / piv_ac[REF].sum())
out["ia_ratio_shuffled_vs_true"] = float(piv_ia["active|a2|th1|shuffled"].sum()
                                          / piv_ia[REF].sum())
json.dump(out, open(sys.argv[2], "w"), indent=2)
print(json.dumps(out, indent=2))
