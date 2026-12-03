"""Residual-clock estimand (design check). Conditions on zone, time bin, visit bin.
Cells: cellz = zone*12 + tbin*3 + vbin (tbin in {0-3,4-7,8-15,16+}, vbin = min(prior visits,2)).
M* = I(info; next | cellz, clock). Clock shuffle within cellz (preserves time and visit structure).
Info shuffle across items (realizable). Null via R replicates."""
import numpy as np, main_v3 as M
from collections import defaultdict
NS = 120 * 1024
def prep(files):
    D = M.load(files)
    item = D["r_item"]; zone = D["zone"].astype(np.int64); mask = D["mask"].astype(np.int64); nxt = D["nxt"]
    n = len(item); t = np.zeros(n, dtype=np.int64); pv = np.zeros(n, dtype=np.int64)
    last = -1; k = 0; counts = {}
    for r in range(n):
        if item[r] != last:
            last = item[r]; k = 0; counts = {}
        t[r] = k; k += 1
        z = int(zone[r]); pv[r] = counts.get(z, 0); counts[z] = pv[r] + 1
    tb = np.digitize(t, [4, 8, 16]); vb = np.minimum(pv, 2)
    cellz = zone * 12 + tb * 3 + vb
    info = D["info_item"][item].astype(np.int64)
    return dict(D=D, cellz=cellz, mask=mask, nxt=nxt, info_row=info, item=item, info_item=D["info_item"].astype(np.int64))
def cmi_s(x, y, s):
    return M.cmi(x, y, s, nx=2, ny=10, ns=NS)
def shuffle_clock_within(cellz, mask, rng):
    out = mask.copy()
    order = np.argsort(cellz, kind="stable")
    sc = cellz[order]
    bounds = np.flatnonzero(np.diff(sc)) + 1
    for seg in np.split(order, bounds):
        if len(seg) > 1:
            out[seg] = mask[rng.permutation(seg)]
    return out
def run(files, R=20, seed=1):
    P = prep(files); rng = np.random.default_rng(seed)
    cz, mk, nx, ir = P["cellz"], P["mask"], P["nxt"], P["info_row"]
    Mobs = cmi_s(ir, nx, cz * 1024 + mk)
    Ir = []
    for r in range(R):
        ref = shuffle_clock_within(cz, mk, rng)
        m1 = cmi_s(ir, nx, cz * 1024 + ref)
        refA = shuffle_clock_within(cz, ref, rng)
        iB = P["info_item"][rng.permutation(len(P["info_item"]))][P["item"]]
        ma = cmi_s(ir, nx, cz * 1024 + refA)
        mb = cmi_s(iB, nx, cz * 1024 + ref)
        mc = cmi_s(iB, nx, cz * 1024 + refA)
        Ir.append(m1 - ma - mb + mc)
    Ir = np.array(Ir)
    # observed interaction: real clock reference, averaged over the same shuffle draws
    obs = []
    for r in range(R):
        mA = shuffle_clock_within(cz, mk, rng)
        iB = P["info_item"][rng.permutation(len(P["info_item"]))][P["item"]]
        obs.append(Mobs - cmi_s(ir, nx, cz * 1024 + mA) - cmi_s(iB, nx, cz * 1024 + mk) + cmi_s(iB, nx, cz * 1024 + mA))
    T = float(np.mean(obs)); med = float(np.median(Ir))
    p = (1 + np.sum(np.abs(Ir - med) >= abs(T - med))) / (R + 1)
    return dict(M_star=Mobs, I_obs=T, null_q025=float(np.quantile(Ir, .025)), null_q975=float(np.quantile(Ir, .975)), p=float(p))
if __name__ == "__main__":
    import sys
    tag = sys.argv[1]
    files = [f"{S}/sbig/{tag}_{s}.npz" for s in (300000, 310000, 320000, 330000)]
    print(tag, run(files, R=int(sys.argv[2])))
