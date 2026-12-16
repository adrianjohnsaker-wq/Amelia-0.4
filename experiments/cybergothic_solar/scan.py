import os, sys, json, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
from solar_world import *
from concurrent.futures import ProcessPoolExecutor
T = 300.

def one(args):
    S, g, seed = args
    w = SolarWorld(Config(seed=seed, actions=400000), Entropy('seeded', seed), S=S, g=g, record=False)
    w.advance(T)
    c = w.cnt
    heats = [a.heat for a in w.agents.values()]
    return dict(S=S, g=g, seed=seed, alive=len(w.agents), ext=len(w.agents) == 0, t=w.now, acts=w.actions,
                peak=w.high_water, melt=c['meltdown'], deaths=c['death'], births=c['birth'],
                intake=w.intake_total, heat=w.heat_gen, oc=0, mut=c['opcode_mutation'])

if __name__ == '__main__':
    Ss = [0.5, 0.7, 0.85, 1.0, 1.25, 1.6, 2.2, 3.0]
    gs = [0.0, 0.15, 0.4, 1.0, 2.5]
    jobs = [(S, g, 1000 + s) for S in Ss for g in gs for s in range(8)]
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(one, jobs, chunksize=4))
    json.dump(rows, open('pilot_results/scan1.json', 'w'))
    print('S\\g  ' + '  '.join(f'{g:>13}' for g in gs))
    for S in Ss:
        cells = []
        for g in gs:
            r = [x for x in rows if x['S'] == S and x['g'] == g]
            cells.append(f"{sum(x['ext'] for x in r)}/8 a{st.mean(x['alive'] for x in r):5.1f} m{st.mean(x['melt'] for x in r):5.0f}")
        print(f'{S:<5}' + '  '.join(f'{c:>13}' for c in cells))
