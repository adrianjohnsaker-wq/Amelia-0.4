"""Mechanism-magnitude diagnostic for pilot 2 (not an outcome estimate). Measures the size of the
flow term that kappa multiplies, against the score it scales, along the walks the walker generates.
Usage: python3 diag_flow_magnitude.py START END ETA"""
import sys, random
import numpy as np
import Numogram as NG
import DynamicNumogram as D
NONDIRECT = [0, 1, 4, 7, 8, 9]; ABSORB = {3, 6}; L = 30
start, end, eta = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
flows, scores, active = [], [], []
for i in range(start, end):
    rng = random.Random(1000003 * i + 17)
    info = rng.randrange(2)
    sysm = NG.TensorBasedNumogramSystem(seed=i)
    zones = D.deep_zones(); gates = D.deep_gates(None)
    bias = np.zeros(10); bias[info] = 0.2
    z = rng.choice(NONDIRECT)
    for t in range(L):
        D.evolve_trait_step(zones, gates, 0.88, 0.72, [0.0] * 10)
        act = np.array([zones[k]["activation"] for k in range(10)], dtype=float)
        T_ = sysm.transition_tensor.numpy().astype(float); M_ = sysm.zone_magnetism.numpy().astype(float)
        mask = sysm.topology_mask.numpy().astype(float)
        tstr = float(sysm.zone_tensors[z].mean(dim=0).mean())
        score = np.clip(mask[z] * (T_[z] + M_[z] + tstr + bias), 0.0, None)
        flow = np.maximum(0.0, act[z] - act)
        live = mask[z] > 0
        flows.extend(flow[live]); scores.extend(score[live]); active.extend((flow[live] > 0).astype(float))
        w = score * (1.0 + 1.0 * flow); tot = w.sum()
        if tot <= 0: nxt = rng.choice([n for n in range(10) if mask[z, n]])
        else: nxt = int(rng.choices(range(10), weights=(w / tot).tolist())[0])
        sysm.update_transition_tensor(z, nxt); sysm.update_zone_magnetism(z, nxt)
        amount = eta * max(0.0, zones[z]["activation"] - zones[nxt]["activation"])
        zones[z]["activation"] = max(0.04, zones[z]["activation"] - 0.5 * amount)
        zones[nxt]["activation"] = min(0.98, zones[nxt]["activation"] + 0.5 * amount)
        z = nxt
        if z in ABSORB: break
f = np.array(flows); s = np.array(scores)
print(f"edges sampled: {len(f)}")
print(f"flow (act[z]-act[n], positive part): mean {f.mean():.4f}, 95th pct {np.quantile(f,.95):.4f}, share > 0 {np.mean(f>0):.3f}")
print(f"score on live edges: mean {s.mean():.4f}, 5th-95th pct {np.quantile(s,.05):.4f}-{np.quantile(s,.95):.4f}")
print(f"kappa*flow relative to score (kappa=1): median ratio {np.median(f[s>0]/s[s>0]):.4f}")
