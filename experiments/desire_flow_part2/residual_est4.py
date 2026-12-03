"""Amendment 4 residual-clock estimand. Cell = (zone, step t in 0..29, vbin = min(prior same-zone visits, 2)).
Clock codes rare within cell (<50 rows) pooled to 1023; cells whose pooled rare group is still <50 are excluded.
Gate: excluded rows <= 1% of all rows. Estimand M* = I(info; next | cell, clock); see AMENDMENT_WALKER_4.md."""
import numpy as np, main_v3 as M
NS = 900 * 1024
def prep(files):
    D = M.load(files)
    item = D["r_item"]; zone = D["zone"].astype(np.int64); mask = D["mask"].astype(np.int64); nxt = D["nxt"].astype(np.int64)
    n = len(item); t = np.zeros(n, np.int64); pv = np.zeros(n, np.int64)
    last = -1; k = 0; counts = {}
    for r in range(n):
        if item[r] != last:
            last = item[r]; k = 0; counts = {}
        t[r] = k; k += 1
        z = int(zone[r]); pv[r] = counts.get(z, 0); counts[z] = pv[r] + 1
    vb = np.minimum(pv, 2)
    cell = zone * 90 + t * 3 + vb
    return dict(cell=cell, mask=mask, nxt=nxt, item=item, info_item=D["info_item"].astype(np.int64))
def gate(cell, mask):
    """Return keep (bool per row), pooled clock code per row, and exclusion report."""
    keys = cell * 1024 + mask
    u, inv, c = np.unique(keys, return_inverse=True, return_counts=True)
    ucell = u // 1024; uclock = u % 1024
    code_u = np.where(c < 50, 1023, uclock)
    # pooled group size per cell for rare clocks
    rare = c < 50
    pooled_n = np.zeros(ucell.max() + 1, np.int64)
    np.add.at(pooled_n, ucell[rare], c[rare])
    # cell keeps if its pooled rare group (if any) has >= 50 rows
    cell_pool_bad = np.zeros(ucell.max() + 1, bool)
    cell_pool_bad[np.unique(ucell[rare])] = True
    bad_cells = cell_pool_bad & (pooled_n < 50)
    keep_u = ~bad_cells[ucell]
    keep = keep_u[inv]
    code_row = code_u[inv]
    excl = int((~keep).sum())
    return keep, code_row, dict(rows=len(cell), excluded_rows=excl, excluded_frac=excl / len(cell),
                                excluded_cells=sorted(int(x) for x in np.flatnonzero(bad_cells)),
                                rare_strata=int(rare.sum()))
if __name__ == "__main__":
    import sys, glob
    S = "/tmp/claude-0/-home-user-Amelia-0-4/02f8050a-faf1-5cab-a28b-f3c9d1e2feee/scratchpad"
    tag = sys.argv[1]
    files = sorted(glob.glob(f"{S}/sbig/{tag}_*.npz"))
    P = prep(files)
    keep, code, rep = gate(P["cell"], P["mask"])
    print(tag, rep)
