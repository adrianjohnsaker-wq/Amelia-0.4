"""Feasibility look 1 (unregistered): does an ecology adapted to a hidden, frozen nutrient pattern respond to a nourishment probe
differently depending on the pattern?  Counterfactual branches from one state: probe vs no probe (deep copies, identical RNG)."""
import os, sys, copy, time, json, random, statistics as st
# The Cybergothic engine (experiments/cybergothic/can2/engine_r7 in the Amelia---Orange repository, 476 KB) is not vendored here.
ENG = os.environ.get('CYBERGOTHIC_ENGINE')
if not ENG: raise SystemExit('set CYBERGOTHIC_ENGINE to the directory that holds digit_world.py, assemblage.py and pilot_stop_screen.py')
sys.path.insert(0, ENG)
from pilot_stop_screen import create_world

class Fixed:
    def random(self): return 0.75     # the environment's regime never changes (draw in [.65,.85) = stay)
    def randrange(self, n): return 0

def adapted_world(seed, pattern, T):
    w = create_world(seed); w.environment_rng = Fixed(); w.regime = list(pattern); w.advance(until_time=float(T)); return w

def intake(w, i0, z, k):
    return sum(e['intake'] for e in w.log[i0:] if e['event']=='field_harvest' and e['zone']==z and e['focus']==k)

def probe_response(w, z, k, delta, window):
    base = copy.deepcopy(w); pr = copy.deepcopy(w)
    t1 = w.now + window
    ib, ip = len(base.log), len(pr.log)
    accepted = min(delta, 2.5 - pr.field[z][k]); pr.field[z][k] += accepted; pr.external_nourishment += accepted
    base.advance(until_time=t1); pr.advance(until_time=t1)
    return intake(pr, ip, z, k) - intake(base, ib, z, k), accepted, sum(1 for a in pr.agents.values() if a.zone == z)

if __name__ == '__main__':
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    delta = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    window = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
    zones = (1, 4, 7)
    t0 = time.time()
    table = {g: {k: [] for k in range(3)} for g in range(3)}   # goal g = every zone supplies channel g
    for g in range(3):
        for s in range(N):
            w = adapted_world(9000 + 17*s, [g]*10, T)
            for z in zones:
                for k in range(3):
                    r, acc, occ = probe_response(w, z, k, delta, window)
                    table[g][k].append(r)
    print('T=%d N=%d delta=%.2f window=%.1f  (%.0f s)' % (T, N, delta, window, time.time()-t0))
    print('mean extra intake from the probe, by hidden goal (rows) and probed channel (columns)  [match = diagonal]')
    for g in range(3):
        print('goal %d: ' % g + '   '.join('k%d %+.3f (sd %.3f)' % (k, st.mean(table[g][k]), st.pstdev(table[g][k])) for k in range(3)))
    match = [x for g in range(3) for x in table[g][g]]; non = [x for g in range(3) for k in range(3) if k != g for x in table[g][k]]
    print('match mean %+.3f (n=%d)   non-match mean %+.3f (n=%d)' % (st.mean(match), len(match), st.mean(non), len(non)))
