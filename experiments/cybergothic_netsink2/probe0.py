import os, sys
os.environ['CG_TOPOLOGY'] = 'canonical'
E = '/home/user/Amelia-0.4/experiments/cybergothic_intronmech_r7/engine'
sys.path.insert(0, E)
from pilot_stop_screen import create_world
from collections import Counter
for seed in (1, 2, 3):
    w = create_world(seed); w.advance(until_time=360.)
    c = Counter(e['event'] for e in w.log)
    print(seed, 'living', len(w.agents), 'births', c['birth'], 'fission', c['fission'], 'deaths', c['death'], 'actions', w.actions, 'env', c['environment'])
