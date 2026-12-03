"""Registered coupling mechanism (OUR mechanism; not a repository mechanism).

Base rule: repository transition scores of Numogram.py (TensorBasedNumogramSystem.predict_transitions),
  score_n = clamp( mask[z,n] * (T[z,n] + M[z,n] + tensor_strength(z) + context_bias(info)[n]), min=0 ).
Coupling (ours): activation flow along each gate z -> n, from the p316 dynamics (evolve_trait_step):
  a_n = max(0, act[z] - act[n])            (positive when the gate carries flow out of z)
  w_n = score_n * (1 + KAPPA * a_n)        (KAPPA = 0 reproduces the repository rule exactly)
  p(n) = w_n / sum(w)
Learning: the repository's update_transition_tensor and update_zone_magnetism, unmodified, after each step.
Clock (derived): bitmask of targets n with a flow out of z (open outgoing gates), from the same activation state.
Information: one-hot zone_bias on digit info in {0,1} (P314 encoding), K = 2.
Per item: fresh TensorBasedNumogramSystem(seed=item), fresh CCRU dynamic state, start uniform over {0,1,4,7,8,9},
L = 30, truncation at entry into {3,6} (entry kept). Stall (sum w = 0): counted; the walk stops.

Usage: python3 gen_coupled.py START END KAPPA OUT.npz
"""
import sys, random
import numpy as np
import torch
import Numogram as NG
import DynamicNumogram as D

NONDIRECT = [0, 1, 4, 7, 8, 9]
ABSORB = {3, 6}
L = 30
KAPPA = None

def run_item(i, info, rng, kappa, amp=0.2):
    sysm = NG.TensorBasedNumogramSystem(seed=i)
    zones = D.deep_zones(); gates = D.deep_gates(None)
    bias = np.zeros(10); bias[info] = amp   # P314 PULSE_AMPLITUDE = 0.2 (repository native); swept
    ts = float(sysm.zone_tensors.mean(dim=1).mean(dim=1).numpy().mean()) if False else None
    z = rng.choice(NONDIRECT)
    rows = []; stalls = 0
    for t in range(L):
        D.evolve_trait_step(zones, gates, 0.88, 0.72, [0.0] * 10)
        act = np.array([zones[k]["activation"] for k in range(10)], dtype=float)
        T_ = sysm.transition_tensor.numpy().astype(float)
        M_ = sysm.zone_magnetism.numpy().astype(float)
        mask = sysm.topology_mask.numpy().astype(float)
        tstr = float(sysm.zone_tensors[z].mean(dim=0).mean())
        raw = mask[z] * (T_[z] + M_[z] + tstr + bias)
        score = np.clip(raw, 0.0, None)
        flow = np.maximum(0.0, act[z] - act)
        clock = sum(1 << n for n in range(10) if mask[z, n] and act[z] > act[n])
        w = score * (1.0 + kappa * flow)
        tot = w.sum()
        if tot <= 0:
            stalls += 1
            outs = [n for n in range(10) if mask[z, n]]
            nxt = rng.choice(outs)
        else:
            p = w / tot
            nxt = int(rng.choices(range(10), weights=p.tolist())[0])
        rows.append((z, clock, nxt, t))
        sysm.update_transition_tensor(z, nxt)
        sysm.update_zone_magnetism(z, nxt)
        z = nxt
        if z in ABSORB:
            return rows, t + 1, stalls
    return rows, None, stalls

def main():
    start, end, kappa, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    amp = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
    info_item, absorb_item, r_item, r_zone, r_mask, r_next = [], [], [], [], [], []
    stall_total = 0
    for i in range(start, end):
        rng = random.Random(1000003 * i + 17)
        info = rng.randrange(2)
        rows, at, st = run_item(i, info, rng, kappa, amp)
        stall_total += st
        info_item.append(info); absorb_item.append(-1 if at is None else at)
        for z, c, n, t in rows:
            r_item.append(i - start); r_zone.append(z); r_mask.append(c); r_next.append(n)
    np.savez(out, info_item=np.array(info_item, dtype=np.int8), absorb_item=np.array(absorb_item, dtype=np.int16),
             r_item=np.array(r_item, dtype=np.int32), r_zone=np.array(r_zone, dtype=np.int8),
             r_mask=np.array(r_mask, dtype=np.int16), r_next=np.array(r_next, dtype=np.int8),
             start=start, end=end, eps=kappa, sub="coupled", stalls=stall_total, amp=amp)
    print("stalls", stall_total, "items", end - start)

if __name__ == "__main__":
    main()
