#!/usr/bin/env python3
"""Corrected Branch 1 preregistered mixed-model analysis of preserved trials."""
from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels
import statsmodels.formula.api as smf


def analyze(input_csv: Path) -> dict:
    trials = pd.read_csv(input_csv)
    data = trials[trials["decoder"].isin(["tikkun", "peeling"])].copy()
    data["topology"] = pd.Categorical(data["topology"], categories=["random", "kabbalah"])
    data["decoder"] = pd.Categorical(data["decoder"], categories=["peeling", "tikkun"])
    data["dose"] = pd.Categorical(data["dose"], categories=[4, 8, 12, 16, 24, 28, 32, 36])

    formula = "rounds ~ C(topology) * C(decoder) * C(dose)"
    model = smf.mixedlm(formula, data, groups=data["seed"], re_formula="1")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fit = model.fit(reml=False, method="lbfgs", maxiter=2000, disp=False)

    fixed_names = list(fit.fe_params.index)
    contrast = np.zeros(len(fixed_names), dtype=float)
    terms = [
        "C(topology)[T.kabbalah]",
        "C(topology)[T.kabbalah]:C(decoder)[T.tikkun]",
        "C(topology)[T.kabbalah]:C(dose)[T.16]",
        "C(topology)[T.kabbalah]:C(decoder)[T.tikkun]:C(dose)[T.16]",
    ]
    for term in terms:
        contrast[fixed_names.index(term)] = 1.0
    test = fit.t_test(contrast.reshape(1, -1))
    ci = test.conf_int()[0]
    return {
        "analysis": "registered Branch 1 mixed-effects model reanalysis",
        "formula": "rounds ~ topology * decoder * categorical(dose) + (1|seed)",
        "fit_formula": formula,
        "fit_method": "maximum likelihood (reml=False), lbfgs",
        "graph_decoder_observations": int(len(data)),
        "seed_groups": int(data["seed"].nunique()),
        "contrast": "kabbalah/Tikkun minus random/Tikkun at dose 16",
        "estimate_rounds": float(test.effect.item()),
        "standard_error": float(test.sd.item()),
        "wald_z": float(test.tvalue.item()),
        "p_two_sided": float(test.pvalue.item()),
        "wald_ci95": [float(ci[0]), float(ci[1])],
        "converged": bool(fit.converged),
        "random_intercept_variance": float(fit.cov_re.iloc[0, 0]),
        "residual_variance": float(fit.scale),
        "boundary_warning": any("boundary" in str(item.message).lower() or "singular" in str(item.message).lower() for item in caught),
        "warnings": [str(item.message) for item in caught],
        "software": {
            "python": __import__("platform").python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "statsmodels": statsmodels.__version__,
        },
        "interpretation_limit": "The random-intercept variance was estimated at the boundary; this is a sensitivity check. The preregistered paired primary tests remain unchanged.",
    }


def main() -> None:
    default_input = Path(__file__).parents[1] / "branch1" / "trials.csv"
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=default_input)
    ap.add_argument("--output", type=Path, default=Path(__file__).with_name("branch1_mixed_model.json"))
    args = ap.parse_args()
    result = analyze(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
