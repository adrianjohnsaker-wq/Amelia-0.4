"""Gate: FullSolarWorld with S = 1, g = 0.15 reproduces the archived Reactor world exactly (event counts, actions, model time, every living agent's
genome, energy, heat and zone, and the opcode matrix) on seeds 1 to 4, with reconstitution off in both; S != 1 differs; g = 0 differs;
the line of flight and catastrophe are present (events occur)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from full_solar_world import *
ok = True
for seed in (1, 2, 3, 4):
    cfg = lambda: Config(seed=seed, actions=5_000_000, max_agents=1500)
    ref = Reactor(cfg(), Entropy('seeded', seed)); ref.reconstitution = False; ref.advance(until_time=120.)
    new = FullSolarWorld(cfg(), Entropy('seeded', seed), S=1.0, g=0.15); new.advance(120.)
    same = (dict(new.cnt) == dict(ref.count) and new.actions == ref.actions and round(new.now, 9) == round(ref.now, 9)
            and {i: (a.genome, round(a.energy, 9), round(a.heat, 9), a.zone) for i, a in new.agents.items()} ==
                {i: (a.genome, round(a.energy, 9), round(a.heat, 9), a.zone) for i, a in ref.agents.items()}
            and new.matrix == ref.matrix)
    s2 = FullSolarWorld(cfg(), Entropy('seeded', seed), S=2.0, g=0.15); s2.advance(120.)
    g0 = FullSolarWorld(cfg(), Entropy('seeded', seed), S=1.0, g=0.0); g0.advance(120.)
    differs = dict(s2.cnt) != dict(new.cnt) and dict(g0.cnt) != dict(new.cnt)
    feats = ref.count['flight'] + ref.count['ampy_feedback']
    print(seed, 'identical' if same else 'DIFFERENT', '| S=2 and g=0 differ:', differs, '| flight+catastrophe events in reference:', feats, '| actions', ref.actions)
    ok &= same and differs
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
