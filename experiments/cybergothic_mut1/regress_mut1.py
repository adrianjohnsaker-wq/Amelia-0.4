"""Hard gate before any confirmatory run: TriWorld with base = 1, K = 0 must reproduce the archived engine on seeds 1-3
(counters, actions, clock, every living agent's genome/energy/zone, and the opcode matrix), and base = 0, K = 0 must differ."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tri_world import *
ok = True
for seed in (1, 2, 3):
    w0 = LE.World(Config(seed=seed, actions=4000), Entropy('seeded', seed)); w0.run()
    w1 = TriWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=1.0, g=0.15, M=0.0, base=1.0, record=False)
    w1.advance(1e9)
    same = (dict(w1.cnt) == dict(w0.count) and w1.actions == w0.actions and round(w1.now, 9) == round(w0.now, 9)
            and {i: (a.genome, round(a.energy, 9), a.zone) for i, a in w1.agents.items()} ==
                {i: (a.genome, round(a.energy, 9), a.zone) for i, a in w0.agents.items()}
            and w1.matrix == w0.matrix)
    w2 = TriWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=1.0, g=0.15, M=0.0, base=0.0, record=False)
    w2.advance(1e9)
    differs = w2.matrix != w0.matrix or dict(w2.cnt) != dict(w0.count)
    print(seed, 'native reproduced: identical' if same else 'native reproduced: DIFFERENT', '| base=0,K=0 differs:', differs, '| actions', w0.actions)
    ok &= same and differs
print('GATE', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
