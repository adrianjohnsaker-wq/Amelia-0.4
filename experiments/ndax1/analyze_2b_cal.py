#!/usr/bin/env python3
"""Applies RULES_2b_cal.md to stage2b_cal/calibration_7000-7019.jsonl."""
import json, sys
import numpy as np
from scipy import stats
from scipy.signal import lombscargle

rows = [json.loads(l) for l in open(sys.argv[1])]
SAMPLE, SHIFT, HORIZON = 100, 10000, 20000
out = {}

def smooth(x):  # trailing 10-sample mean (1000 steps)
    x = np.asarray(x, float)
    return np.array([x[max(0, i - 9):i + 1].mean() for i in range(len(x))])

def graded_latency(prox):
    s = smooth(prox)
    i0, i1 = SHIFT // SAMPLE, (SHIFT + 1000) // SAMPLE  # baseline window index
    B = np.mean(prox[i0 - 20:i0])   # [8000, 10000)
    start = (SHIFT + 1000) // SAMPLE
    for i in range(start, len(s)):
        if s[i] >= 0.9 * B:
            return (i * SAMPLE) - SHIFT, False, B
    return HORIZON - SHIFT, True, B

def hit_latency(hits):
    h = np.zeros(HORIZON, bool); h[np.array(hits, int)] = True
    cs = np.concatenate([[0], np.cumsum(h)])
    base = (cs[SHIFT] - cs[SHIFT - 2000]) / 2000
    for t in range(SHIFT + 1000, HORIZON + 1):
        if (cs[t] - cs[t - 1000]) / 1000 >= 0.8 * base:
            return t - SHIFT, False, base
    return HORIZON - SHIFT, True, base

single = [r for r in rows if r["schedule"] == "single" and r["R_HIT"] == 0.07]
none = [r for r in rows if r["schedule"] == "none"]

# ---- graded primary
lat, cens, Bs = [], [], []
per = {"true": [], "shuffled": []}
for r in single:
    L, c_, B = graded_latency(r["prox"])
    lat.append(L); cens.append(c_); Bs.append(B); per[r["core"]].append(L)
med = float(np.median(lat))
out["graded_latency_median"] = med
out["graded_latency_per_core_median"] = {k: float(np.median(v)) for k, v in per.items()}
out["graded_censored_fraction"] = float(np.mean(cens))
out["graded_baseline_mean"] = float(np.mean(Bs))
gate1 = (med > 1000) and (med < 5000)

# amplitude vs no-shift control noise
amp = []
for r in single:
    p = np.asarray(r["prox"], float)
    i0 = SHIFT // SAMPLE
    B = np.mean(p[i0 - 20:i0])
    amp.append(B - np.mean(p[i0:i0 + 10]))
A = float(np.mean(amp))
ctrl = []
for r in none:
    p = np.asarray(r["prox"], float)
    blocks = [p[SHIFT // SAMPLE + k * 10: SHIFT // SAMPLE + (k + 1) * 10].mean() for k in range(10)]
    ctrl.append(np.std(blocks, ddof=1))
N = float(np.mean(ctrl))
out["amplitude_A"] = A
out["noise_N_control"] = N
out["amplitude_over_noise"] = A / N if N > 0 else float("inf")
gate2 = out["amplitude_over_noise"] >= 3.0
out["gate1_live_window"] = bool(gate1)
out["gate2_amplitude"] = bool(gate2)
out["graded_live"] = bool(gate1 and gate2)

# magnitude measure (only meaningful if live)
M = []
for r in single:
    p = np.asarray(r["prox"], float)
    i0 = SHIFT // SAMPLE
    B = np.mean(p[i0 - 20:i0])
    M.append(p[i0 + 1] / B if B > 0 else np.nan)
out["magnitude_M_median"] = float(np.nanmedian(M))

# secondary: hit-based R sweep
sweep = {}
for R in (0.07, 0.12, 0.20, 0.30):
    rs = [r for r in rows if r["schedule"] == "single" and r["R_HIT"] == R]
    hl = [hit_latency(r["hit_times"]) for r in rs]
    sweep[str(R)] = {
        "median_latency": float(np.median([h[0] for h in hl])),
        "censored": int(sum(h[1] for h in hl)),
        "median_baseline_hits_per_step": float(np.median([h[2] for h in hl])),
        "n": len(rs),
    }
out["hit_sweep_secondary"] = sweep

# acceptance after shift (secondary, descriptive)
post = {"true": [], "shuffled": []}
for r in single:
    if r["R_HIT"] == 0.07:
        post[r["core"]].append(sum(1 for t in r["accept_times"] if SHIFT <= t < SHIFT + 2000))
out["post_shift_accepts_median"] = {k: float(np.median(v)) for k, v in post.items()}
out["post_shift_accepts_mannwhitney_p"] = float(stats.mannwhitneyu(post["true"], post["shuffled"]).pvalue)

# gate-transition spectrum, pre-shift, log-spaced periods 20-5000 (confirmation)
periods = np.geomspace(20, 5000, 600)
pw = []
for r in single:
    if r["R_HIT"] != 0.07 or r["core"] != "true":
        continue
    s = np.zeros(SHIFT)
    idx = [t for t in r["syz_times"] if t < SHIFT]
    if idx:
        s[np.array(idx, int)] = 1.0
    pw.append(lombscargle(np.arange(SHIFT, dtype=float), s - s.mean(), 2 * np.pi / periods))
pw = np.mean(pw, axis=0)
out["spectrum_peak_over_median"] = float(pw.max() / np.median(pw))
out["spectrum_peak_period"] = float(periods[pw.argmax()])
out["spectrum_harmonic_present"] = bool(pw.max() / np.median(pw) >= 5.0)

json.dump(out, open(sys.argv[2], "w"), indent=2)
print(json.dumps(out, indent=2))
