"""Pilot 3 analyser for DESIGN_V3.md (same gates as pilot 2). Design-phase check, not a registered test.
Gates M1-M3 are the pre-set pilot gates. Outcome means and CIs are reported as non-inertness
context only. The interaction mean is withheld; only its item-level SD is printed for sizing.
Usage: python3 analyze_pilot3.py DIR  (DIR holds f0_i0, f0_i1, f1_i0, f1_i1, fk1_i0 .npz)"""
import sys, os
import numpy as np
CAP = 30
def load(path):
    D = np.load(path)
    return D["r_item"], D["r_zone"].astype(int), D["r_next"].astype(int), D["r_mask"].astype(int), D["absorb_item"].astype(int)
def outcomes(path):
    item, zone, nxt, mask, absorb = load(path)
    n = len(absorb)
    starts = np.searchsorted(item, np.arange(n), side="left"); ends = np.searchsorted(item, np.arange(n), side="right")
    gate_ret = np.zeros(n); zone_ret = np.zeros(n); breadth = np.zeros(n); walks = []
    for i, (s, e) in enumerate(zip(starts, ends)):
        seen_edges = set(); visited = set(); gr = zr = 0
        visited.add(zone[s])
        for k in range(s, e):
            z, m = zone[k], nxt[k]
            if (z, m) in seen_edges: gr += 1
            if m in visited: zr += 1
            seen_edges.add((z, m)); visited.add(m)
        steps = max(1, e - s)
        gate_ret[i] = gr / steps; zone_ret[i] = zr / steps; breadth[i] = len(seen_edges)
        walks.append((tuple(nxt[s:e]),))
    length = np.where(absorb >= 0, absorb, CAP).astype(float)
    return dict(gate=gate_ret, zone=zone_ret, breadth=breadth, length=length, walks=walks, absorbed=(absorb >= 0))
def frac_changed(a, b):
    return np.mean([x != y for x, y in zip(a["walks"], b["walks"])])
def ci(x, rng):
    b = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)])
    return x.mean(), np.quantile(b, .025), np.quantile(b, .975)
def main(d):
    names = ["f0_i0", "f0_i1", "f1_i0", "f1_i1", "fk1_i0"]
    C = {k: outcomes(os.path.join(d, k + ".npz")) for k in names}
    n = len(C["f0_i0"]["gate"]); print(f"items per cell: {n}")
    for k in names:
        c = C[k]
        print(f"{k}: gate-return {c['gate'].mean():.4f} (sd {c['gate'].std(ddof=1):.4f})  zone-return {c['zone'].mean():.4f}  "
              f"breadth {c['breadth'].mean():.2f}  length {c['length'].mean():.2f}  absorbed {c['absorbed'].mean():.3f}")
    # M1: feedback (eta=1.0 vs 0) changes walks, for each information level
    m1_i0 = frac_changed(C["f1_i0"], C["f0_i0"]); m1_i1 = frac_changed(C["f1_i1"], C["f0_i1"])
    # M2: information changes walks, with feedback at eta=1.0 and absent
    m2_f1 = frac_changed(C["f1_i1"], C["f1_i0"]); m2_f0 = frac_changed(C["f0_i1"], C["f0_i0"])
    stalls_ok = True  # stalls are recorded in the generator logs and checked separately
    sd_ok = all(C[k]["gate"].std(ddof=1) > 0 for k in names)
    print(f"\nM1 feedback changes walks: info absent {m1_i0:.3f}, info present {m1_i1:.3f}  (gate >= 0.20 both)")
    print(f"M2 info changes walks: feedback off {m2_f0:.3f}, feedback on {m2_f1:.3f}  (gate >= 0.20 both)")
    print(f"M3 primary SD > 0 in every cell: {sd_ok}")
    passed = (min(m1_i0, m1_i1) >= 0.20) and (min(m2_f0, m2_f1) >= 0.20) and sd_ok
    print(f"PILOT 2 GATE: {'PASS' if passed else 'FAIL'}")
    rng = np.random.default_rng(2)
    print("\nNon-inertness context on the primary (paired by seed, item-level mean and 95% bootstrap CI):")
    for label, x in (("feedback | info present", C["f1_i1"]["gate"] - C["f0_i1"]["gate"]),
                     ("feedback | info absent", C["f1_i0"]["gate"] - C["f0_i0"]["gate"]),
                     ("info | feedback on", C["f1_i1"]["gate"] - C["f1_i0"]["gate"]),
                     ("info | feedback off", C["f0_i1"]["gate"] - C["f0_i0"]["gate"]),
                     ("dose: kappa 13.6 vs 1 | feedback on, info absent", C["f1_i0"]["gate"] - C["fk1_i0"]["gate"])):
        m, lo, hi = ci(x, rng)
        print(f"  {label:34s} {m:+.4f}  [{lo:+.4f}, {hi:+.4f}]")
    dd = (C["f1_i1"]["gate"] - C["f1_i0"]["gate"]) - (C["f0_i1"]["gate"] - C["f0_i0"]["gate"])
    print(f"\nSizing input (item-level SD of the double difference, mean withheld): {dd.std(ddof=1):.4f}")
if __name__ == "__main__":
    main(sys.argv[1])
