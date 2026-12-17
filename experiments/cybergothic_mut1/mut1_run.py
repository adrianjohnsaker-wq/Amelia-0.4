"""MUT-1 runner.  One world per (arm, S, base, K, seed); g = 0.15 native, population cap 1,500, horizon t = 300.
Records, per world: survival, births, mutation / meltdown / death counts, the population every 5 time units (cap diagnostic),
and the birth-indexed checkpoints from TriWorld (cumulative distinct executed opcode trigrams, matrix opcode histogram, counters)."""
import json, lzma, os, sys, argparse
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tri_world import *

G_NATIVE, T_END, DT, CAP = 0.15, 300., 5., 1500


def run_cell(arm, S, base, K, seed, cap=CAP):
    w = TriWorld(Config(seed=seed, actions=5_000_000, max_agents=cap), Entropy('seeded', seed),
                 S=S, g=G_NATIVE, M=K, base=base, graph=C.graph_for(arm, seed), record=False)
    pops, first_seen, births_at = [], {}, {}
    n = int(round(T_END / DT))
    for k in range(1, n + 1):
        w.advance(k * DT)
        for a in w.agents.values():
            first_seen.setdefault(a.genome, k * DT)
        pops.append(len(w.agents))
        if k * DT in (100., 250.):
            births_at[k * DT] = w.cnt['birth']
        if not w.agents:
            pops += [0] * (n - k)
            births_at.setdefault(100., w.cnt['birth']); births_at.setdefault(250., w.cnt['birth'])
            break
    return dict(arm=arm, S=S, base=base, K=K, seed=seed, cap=cap, survived=bool(w.agents), alive=len(w.agents),
                births=w.cnt['birth'], deaths=w.cnt['death'], melt=w.cnt['meltdown'], gmut=w.cnt['genome_mutation'],
                omut=w.cnt['opcode_mutation'], gated=w.gated, shrapnel_g=w.shrapnel_g, actions=w.actions, tri_final=len(w.tri), tri_checks=w.checks,
                tri_by_birth=w.tri_by_birth, persisting=sum(1 for a in {x.genome for x in w.agents.values()} if 100. < first_seen.get(a, 0.) <= 250.),
                births_window=births_at[250.] - births_at[100.], founding_hist=w.founding_hist, final_hist=matrix_hist(w.matrix), pops=pops)


def _job(a): return run_cell(*a)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--jobs', required=True, help='JSON file: list of [arm, S, base, K, seed]')
    p.add_argument('--output', required=True); p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    jobs = [tuple(j) for j in json.load(open(a.jobs))]
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(_job, jobs, chunksize=2))
    open(a.output, 'wb').write(lzma.compress((json.dumps(rows, sort_keys=True, separators=(',', ':')) + '\n').encode(), preset=6))
    print('rows', len(rows))
