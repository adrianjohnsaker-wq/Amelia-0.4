"""Long-loop pilot: S0 x (RHO, LAM, WIRE) on chosen arms.  Records survival, births, meltdowns, mean capture multiplier, gates added, investment, population series."""
import json, lzma, os, sys, argparse
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_world import *
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import confirm as C

def run_cell(arm, S0, RHO, LAM, WIRE, seed, cap=1500):
    w = LoopWorld(Config(seed=seed, actions=5_000_000, max_agents=cap), Entropy('seeded', seed), S=S0, g=C.G_NATIVE,
                  RHO=RHO, LAM=LAM, WIRE=WIRE, graph=C.graph_for(arm, seed), record=False)
    pops, szm, szx, edges = [], [], [], []
    n = int(round(C.T_END / C.DT))
    for k in range(1, n + 1):
        w.advance(k * C.DT)
        pops.append(len(w.agents)); szm.append(round(sum(w.Sz) / 10, 4)); szx.append(round(max(w.Sz), 4)); edges.append(sum(len(v) for v in w.graph.values()))
        if not w.agents:
            for l, v in ((pops, 0), (szm, szm[-1]), (szx, szx[-1]), (edges, edges[-1])): l += [v] * (n - k)
            break
    return dict(arm=arm, S0=S0, RHO=RHO, LAM=LAM, WIRE=WIRE, seed=seed, cap=cap, survived=bool(w.agents), alive=len(w.agents), births=w.cnt['birth'] - 36,
                deaths=w.cnt['death'], melt=w.cnt['meltdown'], gates_added=w.gates_added, invested=round(w.invested, 3), Sz_final=[round(x, 3) for x in w.Sz],
                peak=max(pops), pops=pops, Sz_mean=szm, Sz_max=szx, edges=edges)

def _job(a): return run_cell(*a)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--arms', default='canonical'); p.add_argument('--S0', required=True); p.add_argument('--loops', required=True, help='semicolon list of RHO,LAM,WIRE')
    p.add_argument('--cap', type=int, default=1500); p.add_argument('--output', required=True); p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    loops = [tuple(float(x) for x in s.split(',')) for s in a.loops.split(';')]
    jobs = [(arm, float(S), *lp, seed, a.cap) for arm in a.arms.split(',') for S in a.S0.split(',') for lp in loops
            for seed in range(a.first_seed, a.first_seed + a.seeds)]
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(_job, jobs, chunksize=2))
    open(a.output, 'wb').write(lzma.compress((json.dumps(rows, sort_keys=True, separators=(',', ':')) + '\n').encode(), preset=6))
    print('rows', len(rows))
