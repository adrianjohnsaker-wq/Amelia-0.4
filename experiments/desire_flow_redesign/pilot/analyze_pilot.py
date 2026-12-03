"""Design-phase pilot analyser for REDESIGN.md. Not a registered test.
Reports only non-inertness checks (P1 feedback effect, P2 information effect), absorption, stalls,
and item-level SDs for sizing. The interaction contrast's mean is deliberately NOT printed.
Usage: python3 analyze_pilot.py DIR   (DIR holds fb1_inf1, fb1_inf0, fb0_inf1, fb0_inf0 .npz)"""
import sys, os
import numpy as np

CAP = 30

def item_outcomes(path):
    D = np.load(path)
    item = D["r_item"]; zone = D["r_zone"].astype(int); nxt = D["r_next"].astype(int)
    absorb = D["absorb_item"].astype(int)
    n_items = len(absorb)
    ret = np.zeros(n_items); breadth = np.zeros(n_items); steps = np.zeros(n_items)
    starts = np.searchsorted(item, np.arange(n_items), side="left")
    ends = np.searchsorted(item, np.arange(n_items), side="right")
    for i in range(n_items):
        s, e = starts[i], ends[i]
        visited = set(); r = 0; pairs = set()
        for k in range(s, e):
            z, n = zone[k], nxt[k]
            if k == s: visited.add(z)
            if n in visited: r += 1
            visited.add(n); pairs.add((z, n))
        steps[i] = e - s
        ret[i] = r / max(1, e - s)
        breadth[i] = len(pairs)
    length = np.where(absorb >= 0, absorb, CAP).astype(float)
    return dict(ret=ret, breadth=breadth, length=length, absorbed=(absorb >= 0), steps=steps)

def main(d):
    cells = {}
    for name in ("fb1_inf1", "fb1_inf0", "fb0_inf1", "fb0_inf0"):
        cells[name] = item_outcomes(os.path.join(d, name + ".npz"))
    n = len(cells["fb1_inf1"]["ret"])
    print(f"items per cell: {n}")
    for name, c in cells.items():
        print(f"{name}: return {c['ret'].mean():.4f} (sd {c['ret'].std(ddof=1):.4f})  "
              f"breadth {c['breadth'].mean():.2f} (sd {c['breadth'].std(ddof=1):.2f})  "
              f"length {c['length'].mean():.2f}  absorbed {c['absorbed'].mean():.3f}  steps {c['steps'].mean():.2f}")
    # P1: feedback effect, within information level (non-inertness check)
    p1_inf1 = cells["fb1_inf1"]["ret"] - cells["fb0_inf1"]["ret"]
    p1_inf0 = cells["fb1_inf0"]["ret"] - cells["fb0_inf0"]["ret"]
    # P2: information effect, within feedback level (non-inertness check)
    p2_fb1 = cells["fb1_inf1"]["ret"] - cells["fb1_inf0"]["ret"]
    p2_fb0 = cells["fb0_inf1"]["ret"] - cells["fb0_inf0"]["ret"]
    print("\nNon-inertness checks (paired by seed; mean and 95% bootstrap CI of item-level differences):")
    rng = np.random.default_rng(1)
    def ci(x):
        b = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)])
        return x.mean(), np.quantile(b, .025), np.quantile(b, .975)
    for label, x in (("P1 feedback | info", p1_inf1), ("P1 feedback | no info", p1_inf0),
                     ("P2 info | feedback", p2_fb1), ("P2 info | no feedback", p2_fb0)):
        m, lo, hi = ci(x)
        print(f"  {label:24s} {m:+.4f}  [{lo:+.4f}, {hi:+.4f}]")
    # Sizing input: item-level SD of the paired double difference (its mean is not reported)
    dd = (cells["fb1_inf1"]["ret"] - cells["fb1_inf0"]["ret"]) - (cells["fb0_inf1"]["ret"] - cells["fb0_inf0"]["ret"])
    print(f"\nSizing input (SD of item-level double difference, mean withheld): {dd.std(ddof=1):.4f}")

if __name__ == "__main__":
    main(sys.argv[1])
