#!/usr/bin/env python3
"""Exploratory measurement-level audit of B2 (NOT a registered test, NOT data for any claim).

Question: at which measurement level does the order-structure of a passage survive?
Uses unregistered seeds (3999xxx) only. Levels: (S) the memory state immediately after the passage,
(E) the early release window, (L) the late release window (the registered B2 level).
"""
import importlib.util, sys, os, copy, random
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location("bb", os.path.join(ROOT, "experiments/block_b/run.py"))
bb = importlib.util.module_from_spec(spec); spec.loader.exec_module(bb)
bb.CFG.update(bb.SMOKE)
bb.CFG.update(N_TARGET=int(sys.argv[1]) if len(sys.argv) > 1 else 48, MAX_CAND=400)
wt2 = bb.wt2
KEYS = bb.KEYS


def state_vec(p):
    r = p.memory.read_memory_bias()
    return np.array(list(map(float, r.bias_vector)) + [float(r.hysteresis_tension)]
                    + list(map(float, p.memory.zone_strain_history)) + list(map(float, p.deformation_tensor)))


def decode_acc(X):
    # X: lineages x forms x dim ; leave-one-lineage-out nearest centroid, standardised after within-lineage centring
    Xc = X - X.mean(axis=1, keepdims=True)
    s = Xc.reshape(-1, Xc.shape[-1]).std(axis=0, ddof=1)
    s = np.where(s > 1e-12, s, np.inf)
    Xc = Xc / s
    return bb.decode(Xc).mean()


def main():
    intact, scr, edges = bb.make_forms()
    lins, tried = bb.build_lineages(intact, scr)
    n = len(lins)
    S_i, S_s, E_i, E_s, L_i, L_s = [], [], [], [], [], []
    for L in lins:
        pre, e, inputs, probe, seed = L["e"]["pre"], L["e"], L["inputs"], L["probe"], L["seed"]
        rows = {k: [] for k in ("Si", "Ss", "Ei", "Es", "Li", "Ls")}
        for tag, forms in (("i", intact), ("s", scr)):
            for f in forms:
                p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
                rows["S" + tag].append(state_vec(p))
                shell = wt2.release_shell(pre, p.memory, p.deformation_tensor, seed)
                rel = wt2.run_release(shell, probe)
                rows["E" + tag].append(np.array([float(rel["early"][k]) for k in KEYS]))
                rows["L" + tag].append(np.array([float(rel["late"][k]) for k in KEYS]))
        S_i.append(rows["Si"]); S_s.append(rows["Ss"]); E_i.append(rows["Ei"]); E_s.append(rows["Es"]); L_i.append(rows["Li"]); L_s.append(rows["Ls"])
    A = lambda x: np.array(x)
    print("lineages", n, "forms", len(intact), "chance", 1 / len(intact))
    for name, I, S in (("state after passage", S_i, S_s), ("early release", E_i, E_s), ("late release (registered level)", L_i, L_s)):
        print("{:34s} intact {:.3f}  scrambled {:.3f}".format(name, decode_acc(A(I)), decode_acc(A(S))))
    # direct order test at state level: distance(intact_k, twin_k) against distance(intact_k, intact_j)
    SI, SS = A(S_i), A(S_s)
    allv = np.concatenate([SI, SS], axis=1)
    sd = allv.reshape(-1, allv.shape[-1]).std(axis=0, ddof=1); sd = np.where(sd > 1e-12, sd, np.inf)
    d_twin, d_other, d_twin_scr = [], [], []
    for l in range(n):
        for k in range(6):
            d_twin.append((((SI[l, k] - SS[l, k]) / sd) ** 2).sum() ** .5)
            for j in range(6):
                if j != k:
                    d_other.append((((SI[l, k] - SI[l, j]) / sd) ** 2).sum() ** .5)
    print("state-level standardised distance: intact vs its own scrambled twin (same zone multiset) {:.3f}; intact vs a different intact form {:.3f}".format(np.mean(d_twin), np.mean(d_other)))
    # which state components carry the separation
    names = ["bias%d" % i for i in range(len(SI[0, 0]) - 1 - 10 - 10)] + ["hyst"] + ["strain%d" % i for i in range(10)] + ["tens%d" % i for i in range(10)]
    # within-lineage twin differences per component, relative to between-form spread
    tw = np.abs(SI - SS).mean(axis=(0, 1)); ot = np.abs(SI[:, :, None] - SI[:, None, :]).mean(axis=(0, 1, 2)) * 6 / 5
    top = np.argsort(-(tw / np.where(ot > 1e-12, ot, np.inf)))[:6]
    print("components where order (twin difference) is largest relative to between-form difference:")
    for i in top:
        print("  {:8s} twin {:.4f} between-form {:.4f}".format(names[i] if i < len(names) else str(i), tw[i], ot[i]))


main()


def paired_gate_validity(n_lin=48):
    """Exploratory: does gate-valid ordering (intact) shift the memory state consistently relative to its same-multiset scramble?"""
    intact, scr, edges = bb.make_forms()
    lins, _ = bb.build_lineages(intact, scr)
    feats = {"strain_mass": [], "hysteresis": [], "bias_mag": [], "strain_hhi": []}
    for L in lins:
        pre, e, inputs, seed = L["e"]["pre"], L["e"], L["inputs"], L["seed"]
        d = {k: [] for k in feats}
        for fi, fs in zip(intact, scr):
            vals = []
            for f in (fi, fs):
                p, _ = wt2.passage_real(pre, inputs[0], e["target"], f)
                r = p.memory.read_memory_bias()
                st = np.array(list(map(float, p.memory.zone_strain_history)))
                vals.append({"strain_mass": st.sum(), "hysteresis": float(r.hysteresis_tension),
                             "bias_mag": float(np.mean(np.abs(np.array(list(map(float, r.bias_vector)))))),
                             "strain_hhi": float(((st / st.sum()) ** 2).sum()) if st.sum() else 0.0})
            for k in feats:
                d[k].append(vals[0][k] - vals[1][k])
        for k in feats:
            feats[k].append(float(np.mean(d[k])))
    print("\nGate-valid ordering minus same-multiset scramble, state level, mean over 6 form pairs per lineage (n=%d):" % len(lins))
    rng = np.random.default_rng(1)
    for k, v in feats.items():
        v = np.array(v); sd = v.std(ddof=1)
        dz = v.mean() / sd if sd > 1e-12 else 0.0
        obs = abs(v.mean()); ge = 0
        for _ in range(5000):
            ge += abs((v * rng.choice([-1, 1], len(v))).mean()) >= obs - 1e-15
        print("  {:12s} mean {:+.4f}  d_z {:+.2f}  sign-flip p {:.4f}".format(k, v.mean(), dz, (1 + ge) / 5001))


paired_gate_validity()
