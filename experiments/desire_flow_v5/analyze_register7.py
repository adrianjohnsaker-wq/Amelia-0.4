"""Register 7 analysis (REGISTER_7_SINGLE_SWAP.md).
Primary: D(s) = [v(S1) - v(C1)] - 0.5 * [v(B02) - v(C1)], v = viable / events, seeds where the first
accepted swap falls within the B02 prefix (10 attempts) and S1 is valid. Bootstrap 95% CI,
random.Random(12345), 10000 resamples. Secondary: descriptive contrasts for k = 1..6 on valid seeds.
Usage: python3 analyze_register7.py DATA.jsonl"""
import json
import random
import sys

import flow11 as S

B = 10000
PREFIX_ATTEMPTS = round(0.02 * 20 * 25)  # = 10, the B02 prefix (25 non-loop canonical edges)
MIN_ANALYSABLE = 380


def v(r):
    return r["viable"] / r["events"]


def n_(r):
    return r["novel_viable"] / r["events"]


def boot_ci(vals, seed=12345):
    rng = random.Random(seed)
    n = len(vals)
    means = []
    for _ in range(B):
        means.append(sum(vals[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return means[int(0.025 * B)], means[int(0.975 * B) - 1]


def main(path):
    rows = [json.loads(line) for line in open(path)]
    by = {}
    for r in rows:
        by.setdefault(r["seed"], {})[r["cell"]] = r

    # Primary
    prim, excl_reasons = [], {"S1_invalid": 0, "first_swap_after_prefix": 0, "missing_cell": 0}
    for s in sorted(by):
        c = by[s]
        if "C1" not in c or "B02" not in c or "S1" not in c:
            excl_reasons["missing_cell"] += 1
            continue
        if c["S1"].get("invalid"):
            excl_reasons["S1_invalid"] += 1
            continue
        sw = S.path_swaps(s)
        if not sw or sw[0]["attempt"] > PREFIX_ATTEMPTS:
            excl_reasons["first_swap_after_prefix"] += 1
            continue
        prim.append(v(c["S1"]) - v(c["C1"]) - 0.5 * (v(c["B02"]) - v(c["C1"])))
    print(f"Primary: analysable seeds {len(prim)} of {len(by)}; exclusions {excl_reasons}")
    if len(prim) < MIN_ANALYSABLE:
        print("PRIMARY NOT ANALYSABLE: fewer than", MIN_ANALYSABLE, "analysable seeds")
    else:
        mean = sum(prim) / len(prim)
        lo, hi = boot_ci(prim)
        if hi < 0:
            verdict = "SUPPORTED"
        elif lo > 0:
            verdict = "REFUTED (spread)"
        else:
            verdict = "UNRESOLVED"
        print(f"Primary mean D = {mean:.5f}, 95% CI [{lo:.5f}, {hi:.5f}]; verdict: {verdict}")

    # Cumulative drop on the same analysable-style seeds (all seeds with C1 and B02)
    dc = [v(by[s]["B02"]) - v(by[s]["C1"]) for s in by if "B02" in by[s] and "C1" in by[s]]
    lo, hi = boot_ci(dc)
    print(f"Descriptive Dcum (B02 - C1): n {len(dc)}, mean {sum(dc)/len(dc):.5f}, CI [{lo:.5f}, {hi:.5f}]")

    # Secondary descriptive per k
    print("Descriptive per single swap k (valid seeds only):")
    for k in range(1, 7):
        lab = f"S{k}"
        excl = sum(1 for s in by if by[s].get(lab, {}).get("invalid"))
        pairs = [s for s in by if lab in by[s] and not by[s][lab].get("invalid") and "C1" in by[s]]
        d = [v(by[s][lab]) - v(by[s]["C1"]) for s in pairs]
        nv = [n_(by[s][lab]) - n_(by[s]["C1"]) for s in pairs]
        if not d:
            print(f"  k={k}: no valid seeds")
            continue
        dlo, dhi = boot_ci(d)
        nlo, nhi = boot_ci(nv)
        print(f"  k={k}: valid {len(d)}, invalid {excl}; dV mean {sum(d)/len(d):.5f} CI [{dlo:.5f}, {dhi:.5f}]; "
              f"dNovel mean {sum(nv)/len(nv):.6f} CI [{nlo:.6f}, {nhi:.6f}]")


if __name__ == "__main__":
    main(sys.argv[1])
