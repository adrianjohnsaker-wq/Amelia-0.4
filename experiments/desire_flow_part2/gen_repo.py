"""Option B generator: repository-native transition rule, unmodified.

Transition: TensorBasedNumogramSystem.predict_transitions(zone, context) from Numogram.py (60bc57df),
context = {"zone_bias": one-hot pulse on the information digit}, as in P314Experiment1._zone_bias.
Learning: after each committed transition, the repository's own update_transition_tensor and
update_zone_magnetism are applied (unmodified). The next zone is drawn by our rng from the
predicted distribution (the repository's transition() draws from its own generator; the learning
rule is identical).

Clock: a derived, repository-native time-varying state: clock_t = 1 if the sum of zone_magnetism
over the topology edges leaving the current zone is > 0, else 0. Pre-registered binary threshold.

Information: K = 2 classes (digit 0 or 1). K = 10 (all digits) is robustness only.
Per item: fresh TensorBasedNumogramSystem (seed = item index); start uniform over NONDIRECT; L = 30;
truncated at entry into {3,6} (entry transition kept).

Usage: python3 gen_repo.py START END OUT.npz [frozen]   (frozen = learning disabled, control)
"""
import sys, random
import numpy as np
import Numogram as NG

NONDIRECT = [0, 1, 4, 7, 8, 9]
ABSORB = {3, 6}
L = 30
PULSE = 1.0
FROZEN = len(sys.argv) > 5 and sys.argv[5] == "frozen"

class Frozen(NG.TensorBasedNumogramSystem):
    def update_transition_tensor(self, current_zone, next_zone, intensity=1.0):
        return None
    def update_zone_magnetism(self, current_zone, next_zone):
        return None

def clock_bit(sysm, z):
    mask = sysm.topology_mask[z]
    mag = sysm.zone_magnetism[z]
    s = float((mag * mask).sum())
    return 1 if s > 0 else 0

def run_item(i, info, rng):
    cls = Frozen if FROZEN else NG.TensorBasedNumogramSystem
    sysm = cls(seed=i)
    bias = [0.0] * 10
    bias[info] = PULSE
    ctx = {"zone_bias": bias}
    z = rng.choice(NONDIRECT)
    rows = []
    for t in range(L):
        probs, _ = sysm.predict_transitions(z, ctx)
        p = probs.detach().numpy().astype(float)
        p = p / p.sum()
        nxt = int(rng.choices(range(10), weights=p.tolist())[0])
        c = clock_bit(sysm, z)
        rows.append((z, c, nxt, t))
        sysm.update_transition_tensor(z, nxt)
        sysm.update_zone_magnetism(z, nxt)
        z = nxt
        if z in ABSORB:
            return rows, t + 1
    return rows, None

def main():
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    info_item, absorb_item, r_item, r_zone, r_mask, r_next = [], [], [], [], [], []
    for i in range(start, end):
        rng = random.Random(1000003 * i + 17)
        info = rng.randrange(2)
        rows, at = run_item(i, info, rng)
        info_item.append(info); absorb_item.append(-1 if at is None else at)
        for z, c, n, t in rows:
            r_item.append(i - start); r_zone.append(z); r_mask.append(c); r_next.append(n)
    np.savez(out, info_item=np.array(info_item, dtype=np.int8), absorb_item=np.array(absorb_item, dtype=np.int16),
             r_item=np.array(r_item, dtype=np.int32), r_zone=np.array(r_zone, dtype=np.int8),
             r_mask=np.array(r_mask, dtype=np.int16), r_next=np.array(r_next, dtype=np.int8),
             start=start, end=end, eps=0.0, sub="repo" + ("_frozen" if FROZEN else ""))

if __name__ == "__main__":
    main()
