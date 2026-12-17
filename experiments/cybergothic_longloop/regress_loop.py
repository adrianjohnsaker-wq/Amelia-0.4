"""Gate: LoopWorld with RHO = 0 reproduces SolarWorld exactly (counters, actions, clock, agents, matrix, graph) on seeds 1-3, for capture and wiring settings;
and RHO > 0 changes the run (so the gate is not vacuous)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_world import *
ok = True
def sig(w): return (dict(w.cnt), w.actions, round(w.now, 9), {i: (a.genome, round(a.energy, 9), a.zone) for i, a in w.agents.items()}, w.matrix, dict(w.graph))
for seed in (1, 2, 3):
    for S in (1.0, 1.5):
        w0 = SolarWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, record=False); w0.advance(1e9)
        w1 = LoopWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, RHO=0.0, LAM=0.5, WIRE=0.5, record=False); w1.advance(1e9)
        w2 = LoopWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, RHO=0.2, LAM=0.5, WIRE=0.5, record=False); w2.advance(1e9)
        same, differs = sig(w0) == sig(w1), sig(w0) != sig(w2)
        print(seed, S, 'RHO=0 identical' if same else 'RHO=0 DIFFERENT', '| RHO>0 differs:', differs, '| gates added', w2.gates_added, 'max Sz', round(max(w2.Sz), 2))
        ok &= same and differs
# replay gate: with RHO = 0 and a constant schedule S, the replay world is exactly SolarWorld(S); with RHO > 0 it differs
for seed in (1, 2, 3):
    S = 1.3
    w0 = SolarWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, record=False); w0.advance(1e9)
    w1 = LoopWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=1.0, g=0.15, RHO=0.0, schedule=[[S] * 400 for _ in range(10)], record=False); w1.advance(1e9)
    w2 = LoopWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=1.0, g=0.15, RHO=0.05, schedule=[[S] * 400 for _ in range(10)], record=False); w2.advance(1e9)
    same, differs = sig(w0) == sig(w1), sig(w0) != sig(w2)
    print(seed, 'replay(RHO=0, constant schedule) identical to SolarWorld' if same else 'replay DIFFERENT', '| replay with cost differs:', differs)
    ok &= same and differs
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
