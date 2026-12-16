import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from measures import *
from concurrent.futures import ProcessPoolExecutor
def capjob(a):
    S, g, seed, arm = a
    out, _, _ = measure(S, g, seed, arm, max_agents=1500)
    out['cap'] = 1500
    return out
def twjob(a):
    S, g, seed, arm = a
    d = twin_divergence(S, g, seed, arm)
    return dict(S=S, g=g, seed=seed, arm=arm, d=d)
if __name__ == '__main__':
    Ss = [1.0, 1.3, 1.6, 2.0, 3.0, 5.0]
    jobs = [(S, g, 7000 + s, arm) for arm in ['canonical', 'closed', 'open'] for S in Ss for g in (0.15, 1.5) for s in range(8)]
    tw = [(S, 0.15, 8000 + s, arm) for arm in ['canonical', 'closed', 'open'] for S in [1.0,1.2,1.4,1.6,1.8,2.2,3.0] for s in range(12)]
    with ProcessPoolExecutor(4) as ex:
        cap = list(ex.map(capjob, jobs, chunksize=2))
        json.dump(cap, open('pilot_results/pilot3_cap.json', 'w'))
        t = list(ex.map(twjob, tw, chunksize=4))
        json.dump(t, open('pilot_results/pilot3_twin.json', 'w'))
