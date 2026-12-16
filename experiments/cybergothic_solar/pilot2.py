import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from measures import *
from concurrent.futures import ProcessPoolExecutor
def job(a):
    S, g, seed, arm = a
    out, _, _ = measure(S, g, seed, arm)
    return out
if __name__ == '__main__':
    Ss = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.5]
    gs = [0.0, 0.15, 0.5, 1.5, 4.0]
    arms = ['canonical', 'closed', 'open']
    jobs = [(S, g, 5000 + s, arm) for arm in arms for S in Ss for g in gs for s in range(12)]
    print(len(jobs), flush=True)
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(job, jobs, chunksize=8))
    json.dump(rows, open('pilot_results/pilot2.json', 'w'))
