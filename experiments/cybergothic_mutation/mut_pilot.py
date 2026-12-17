"""Mutation-wing pilot: S x M grid on two arms, SOLAR-1's measures (survival, persisting innovations per birth)."""
import json, lzma, os, sys, argparse
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mut_world import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cybergothic_solar"))
import confirm as C   # frozen SOLAR-1 runner: graph_for and constants

def run_cell(arm, S, M, seed, cap=1500, base=1.0):
    w = MutWorld(Config(seed=seed, actions=5_000_000, max_agents=cap), Entropy('seeded', seed),
                 S=S, g=C.G_NATIVE, M=M, base=base, graph=C.graph_for(arm, seed), record=False)
    first_seen, pops, births_at = {}, [], {}
    n = int(round(C.T_END / C.DT))
    for k in range(1, n + 1):
        t = k * C.DT
        w.advance(t)
        for a in w.agents.values():
            first_seen.setdefault(a.genome, t)
        pops.append(len(w.agents))
        if t in (C.T_BURN, C.T_LAST_NEW):
            births_at[t] = w.cnt['birth']
        if not w.agents:
            pops += [0] * (n - k)
            births_at.setdefault(C.T_BURN, w.cnt['birth']); births_at.setdefault(C.T_LAST_NEW, w.cnt['birth'])
            break
    living = {a.genome for a in w.agents.values()}
    lens = [len(a.genome) for a in w.agents.values()]
    return dict(arm=arm, S=S, M=M, base=base, seed=seed, cap=cap, survived=bool(w.agents), alive=len(w.agents),
                births_window=births_at[C.T_LAST_NEW] - births_at[C.T_BURN], births_total=w.cnt['birth'],
                persisting=sum(1 for g in living if C.T_BURN < first_seen.get(g, 0.) <= C.T_LAST_NEW),
                genome_mut=w.cnt['genome_mutation'], op_mut=w.cnt['opcode_mutation'], melt=w.cnt['meltdown'],
                deaths=w.cnt['death'], actions=w.actions, mean_len=(sum(lens) / len(lens)) if lens else None,
                peak=max(pops), pops=pops)

def _job(a): return run_cell(*a)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--arms', default='canonical,open'); p.add_argument('--S', required=True); p.add_argument('--M', required=True)
    p.add_argument('--cap', type=int, default=1500); p.add_argument('--base', type=float, default=1.0); p.add_argument('--output', required=True); p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    jobs = [(arm, float(S), float(M), seed, a.cap, a.base) for arm in a.arms.split(',') for S in a.S.split(',') for M in a.M.split(',')
            for seed in range(a.first_seed, a.first_seed + a.seeds)]
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(_job, jobs, chunksize=4))
    open(a.output, 'wb').write(lzma.compress((json.dumps(rows, sort_keys=True, separators=(',', ':')) + '\n').encode(), preset=6))
    print('rows', len(rows))
