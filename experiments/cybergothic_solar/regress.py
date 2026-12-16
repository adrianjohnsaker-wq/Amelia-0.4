import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(__file__))
from solar_world import *
# original engine, full log, action-limited
for seed in (1, 2, 3):
    cfg = Config(seed=seed, actions=4000)
    w0 = LE.World(cfg, Entropy('seeded', seed)); w0.run()
    h0 = hashlib.sha256(json.dumps(w0.log, sort_keys=True).encode()).hexdigest()[:16]
    # same, via SolarWorld with the full log reconstructed: compare counters + state instead (lean logging)
    w1 = SolarWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=1.0, g=0.15)
    w1.advance(1e9)
    same = (dict(w1.cnt) == dict(w0.count) and w1.actions == w0.actions and round(w1.now, 9) == round(w0.now, 9)
            and {i: (a.genome, round(a.energy, 9), a.zone) for i, a in w1.agents.items()} ==
                {i: (a.genome, round(a.energy, 9), a.zone) for i, a in w0.agents.items()}
            and w1.matrix == w0.matrix)
    print(seed, 'identical' if same else 'DIFFERENT', w0.actions, len(w0.agents), h0)
