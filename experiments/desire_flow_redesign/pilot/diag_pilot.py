"""Mechanism-magnitude check for the pilot: do the arms produce different walks at all? (Not an outcome estimate.)
Usage: python3 diag_pilot.py DIR"""
import sys, os, numpy as np
d = sys.argv[1]
def load(n):
    D = np.load(os.path.join(d, n + ".npz"))
    return D["r_item"], D["r_zone"].astype(int), D["r_next"].astype(int), D["r_mask"].astype(int)
def walks(item, zone, nxt, mask):
    n = item.max() + 1
    starts = np.searchsorted(item, np.arange(n), side="left"); ends = np.searchsorted(item, np.arange(n), side="right")
    return [(tuple(nxt[s:e]), tuple(mask[s:e])) for s, e in zip(starts, ends)]
A = {k: walks(*load(k)) for k in ("fb1_inf1", "fb1_inf0", "fb0_inf1", "fb0_inf0")}
def same(a, b):
    return np.mean([x == y for x, y in zip(A[a], A[b])])
print("walks identical, feedback on vs off (info on):  ", round(same("fb1_inf1", "fb0_inf1"), 4))
print("walks identical, feedback on vs off (info off): ", round(same("fb1_inf0", "fb0_inf0"), 4))
print("walks identical, info on vs off (feedback on):  ", round(same("fb1_inf1", "fb1_inf0"), 4))
print("walks identical, info on vs off (feedback off): ", round(same("fb0_inf1", "fb0_inf0"), 4))
