#!/usr/bin/env python3
"""Applies RULES_2b_pilot.md to stage2b_pilot_6000-6019.jsonl."""
import json, sys
import numpy as np
from scipy import stats

ROWS = [json.loads(l) for l in open(sys.argv[1])]
SHIFT, HORIZON, B_WIN, R_WIN, THRESH = 10000, 20000, 2000, 1000, 0.8
out = {}

def latency(hits):
    h = np.zeros(HORIZON, dtype=bool)
    h[np.array(hits, dtype=int)] = True
    base = h[SHIFT - B_WIN:SHIFT].sum() / B_WIN
    cs = np.concatenate([[0], np.cumsum(h)])
    for t in range(SHIFT + 1000, HORIZON + 1):
        r = (cs[t] - cs[t - R_WIN]) / R_WIN
        if r >= THRESH * base:
            return t - SHIFT, False, base
    return HORIZON - SHIFT, True, base  # censored at horizon

lat = {"true": [], "shuffled": []}
cens = {"true": [], "shuffled": []}
base = {"true": [], "shuffled": []}
post_acc = {"true": [], "shuffled": []}
surv_n = {"true": [0, 0], "shuffled": [0, 0]}
for r in ROWS:
    L, c_, b = latency(r["hit_times"])
    lat[r["core"]].append(L); cens[r["core"]].append(c_); base[r["core"]].append(b)
    post_acc[r["core"]].append(sum(1 for t in r["accept_times"] if SHIFT <= t < SHIFT + 2000))
    for n, u in r["survival"]:
        surv_n[r["core"]][0] += n; surv_n[r["core"]][1] += u

pooled = lat["true"] + lat["shuffled"]
cens_frac = (sum(cens["true"]) + sum(cens["shuffled"])) / len(pooled)
out["censored_fraction"] = cens_frac
out["median_latency_pooled"] = float(np.median(pooled))
out["period_rule_valid"] = cens_frac <= 0.5
if cens_frac <= 0.5:
    T_r = float(np.median(pooled))
    out["T_r"] = T_r
    out["P_slow_primary"] = 4 * T_r
    out["P_fast_stress"] = 1 * T_r
out["per_core"] = {k: {"median_latency": float(np.median(v)), "censored": int(sum(cens[k])),
                       "mean_baseline_hit_rate": float(np.mean(base[k])),
                       "median_post_shift_accepts_2000": float(np.median(post_acc[k]))}
                   for k, v in lat.items()}
mw = stats.mannwhitneyu(lat["true"], lat["shuffled"], alternative="two-sided")
out["core_latency_mannwhitney_p"] = float(mw.pvalue)

n_fl, n_use = surv_n["true"][0] + surv_n["shuffled"][0], surv_n["true"][1] + surv_n["shuffled"][1]
S = n_use / n_fl if n_fl else float("nan")
out["usefulness_survival_S"] = S
if S > 0.90:
    out["magnitude_verdict"] = "too gentle: extend once upward to 75%"
elif S < 0.10:
    out["magnitude_verdict"] = "saturates: extend once downward to 25%"
else:
    out["magnitude_verdict"] = "50% stands"

# Gate harmonic check on pre-shift syzygy indicator
grid = np.arange(20, 5001)
freqs = 1.0 / grid
pw = []
T_pre = SHIFT
for r in ROWS:
    s = np.zeros(T_pre)
    idx = [t for t in r["syz_times"] if t < T_pre]
    s[np.array(idx, dtype=int)] = 1.0 if idx else 0.0
    if idx:
        s[np.array(idx, dtype=int)] = 1.0
    lsp = __import__("scipy.signal", fromlist=["lombscargle"]).lombscargle(
        np.arange(T_pre, dtype=float), s - s.mean(), 2 * np.pi * freqs)
    pw.append(lsp)
pw = np.mean(pw, axis=0)
peak = float(pw.max() / np.median(pw))
Tg = float(grid[int(pw.argmax())])
out["harmonic_peak_over_median"] = peak
out["harmonic_present"] = peak >= 5.0
if peak >= 5.0 and cens_frac <= 0.5:
    ok = [k for k in range(1, 5) if abs(T_r - k * Tg) <= 0.25 * k * Tg]
    out["T_g"] = Tg
    out["T_r_within_25pct_of_harmonic_k"] = ok
json.dump(out, open(sys.argv[2], "w"), indent=2)
print(json.dumps(out, indent=2))
