import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mut_world import *
for seed in (1, 2, 3):
    for S in (1.0, 1.6):
        w0 = SolarWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15); w0.advance(1e9)
        w1 = MutWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, M=0.0); w1.advance(1e9)
        w2 = MutWorld(Config(seed=seed, actions=4000), Entropy('seeded', seed), S=S, g=0.15, M=10.0); w2.advance(1e9)
        key = lambda w: (dict(w.cnt), w.actions, round(w.now, 9), w.matrix, {i: (a.genome, round(a.energy, 9)) for i, a in w.agents.items()})
        print(seed, S, 'M=0 identical to SolarWorld:', key(w0) == key(w1), '| M=10 differs:', key(w0) != key(w2),
              '| mutations', w0.cnt['genome_mutation'], '->', w2.cnt['genome_mutation'])
