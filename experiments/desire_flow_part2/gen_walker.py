"""Walker-driven activation mechanism (OUR mechanism). v4 of the coupling.

Base rule: repository transition scores (Numogram.py, 60bc57df), unmodified.
Coupling (as in gen_coupled.py): w_n = score_n * (1 + KAPPA * a_n), a_n = max(0, act[z] - act[n]).
Activation: p316 evolve_trait_step (time dynamics, unmodified) PLUS a walker transfer (ours):
  after the walk takes gate z -> n, amount = ETA * (act[z] - act[n]) if positive, else 0;
  act[z] -= 0.5 * amount;  act[n] += 0.5 * amount;  clipped to [0.04, 0.98].
  The 0.5 split and the clip follow evolve_trait_step's gate transfer; ETA = 0.12 mirrors its 0.12 gate scale
  with permeability 1 and resistance 0 (our choice of values, registered).
Clock: open-set bitmask of outgoing targets with a flow out of z (from the walker-driven activation).
Information: one-hot zone_bias, digit in {0,1}, amplitude AMP (repository native 0.2).
Item: fresh TensorBasedNumogramSystem(seed=item), fresh CCRU state, start in {0,1,4,7,8,9}, L = 30, absorb at {3,6}.

Usage: python3 gen_walker.py START END KAPPA AMP OUT.npz [ETA]
"""
import sys, random
import numpy as np
import Numogram as NG
import DynamicNumogram as D

NONDIRECT = [0, 1, 4, 7, 8, 9]
ABSORB = {3, 6}
L = 30
ETA_DEFAULT = 0.12

def run_item(i, info, rng, kappa, amp, eta):
    sysm = NG.TensorBasedNumogramSystem(seed=i)
    zones = D.deep_zones(); gates = D.deep_gates(None)
    bias = np.zeros(10); bias[info] = amp
    z = rng.choice(NONDIRECT)
    rows = []; stalls = 0
    for t in range(L):
        D.evolve_trait_step(zones, gates, 0.88, 0.72, [0.0] * 10)
        act = np.array([zones[k]["activation"] for k in range(10)], dtype=float)
        T_ = sysm.transition_tensor.numpy().astype(float)
        M_ = sysm.zone_magnetism.numpy().astype(float)
        mask = sysm.topology_mask.numpy().astype(float)
        tstr = float(sysm.zone_tensors[z].mean(dim=0).mean())
        score = np.clip(mask[z] * (T_[z] + M_[z] + tstr + bias), 0.0, None)
        flow = np.maximum(0.0, act[z] - act)
        clock = sum(1 << n for n in range(10) if mask[z, n] and act[z] > act[n])
        w = score * (1.0 + kappa * flow)
        tot = w.sum()
        if tot <= 0:
            stalls += 1
            nxt = rng.choice([n for n in range(10) if mask[z, n]])
        else:
            nxt = int(rng.choices(range(10), weights=(w / tot).tolist())[0])
        rows.append((z, clock, nxt, t))
        sysm.update_transition_tensor(z, nxt)
        sysm.update_zone_magnetism(z, nxt)
        # walker transfer along the gate taken (ours)
        amount = eta * max(0.0, zones[z]["activation"] - zones[nxt]["activation"])
        zones[z]["activation"] = max(0.04, zones[z]["activation"] - 0.5 * amount)
        zones[nxt]["activation"] = min(0.98, zones[nxt]["activation"] + 0.5 * amount)
        z = nxt
        if z in ABSORB:
            return rows, t + 1, stalls
    return rows, None, stalls

def main():
    start, end, kappa, amp, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    eta = float(sys.argv[6]) if len(sys.argv) > 6 else ETA_DEFAULT
    info_item, absorb_item, r_item, r_zone, r_mask, r_next = [], [], [], [], [], []
    stall_total = 0
    for i in range(start, end):
        rng = random.Random(1000003 * i + 17)
        info = rng.randrange(2)
        rows, at, st = run_item(i, info, rng, kappa, amp, eta)
        stall_total += st
        info_item.append(info); absorb_item.append(-1 if at is None else at)
        for z, c, n, t in rows:
            r_item.append(i - start); r_zone.append(z); r_mask.append(c); r_next.append(n)
    np.savez(out, info_item=np.array(info_item, dtype=np.int8), absorb_item=np.array(absorb_item, dtype=np.int16),
             r_item=np.array(r_item, dtype=np.int32), r_zone=np.array(r_zone, dtype=np.int8),
             r_mask=np.array(r_mask, dtype=np.int16), r_next=np.array(r_next, dtype=np.int8),
             start=start, end=end, eps=kappa, sub="walker", stalls=stall_total, amp=amp, eta=eta)
    print("stalls", stall_total, "items", end - start)

if __name__ == "__main__":
    main()
