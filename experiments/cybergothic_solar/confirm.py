"""Confirmatory runner for the CyberGothic solar-influx study (SOLAR-1).

Imports the frozen harness (solar_world.py, graph_control.py) unchanged.  One world per (arm, S, seed); g is the native 0.15.
Genomes of all living agents are sampled every 5 model-time units.  A *persisting innovation* is a genome string whose first
sampled appearance is in (100, 250] and that is carried by a living agent at t = 300.
"""
import argparse, json, lzma, os, sys, hashlib
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solar_world import SolarWorld, Config, Entropy
import graph_control as GC

G_NATIVE = 0.15
T_END, T_BURN, T_LAST_NEW, DT = 300., 100., 250., 5.
ARMS = ('canonical', 'closed', 'open')


def graph_for(arm, seed):
    if arm == 'canonical':
        return None
    closed, _ = GC.closed_graph(seed)
    edges = closed if arm == 'closed' else GC.open_graph(closed, seed)[0]
    return GC.as_adjacency(edges)


def run_cell(arm, S, seed, cap):
    w = SolarWorld(Config(seed=seed, actions=5_000_000, max_agents=cap), Entropy('seeded', seed),
                   S=S, g=G_NATIVE, graph=graph_for(arm, seed), record=False)
    first_seen, pops, cap_first = {}, [], None
    births_at = {}
    t = 0.
    n = int(round(T_END / DT))
    for k in range(1, n + 1):
        t = k * DT
        w.advance(t)
        for a in w.agents.values():
            if a.genome not in first_seen:
                first_seen[a.genome] = t
        pops.append(len(w.agents))
        if cap_first is None and w.cnt['population_cap'] > 0:
            cap_first = t
        if k * DT in (T_BURN, T_LAST_NEW):
            births_at[k * DT] = w.cnt['birth']
        if not w.agents:
            for kk in range(k + 1, n + 1):
                pops.append(0)
            if T_BURN not in births_at: births_at[T_BURN] = w.cnt['birth']
            if T_LAST_NEW not in births_at: births_at[T_LAST_NEW] = w.cnt['birth']
            break
    living = {a.genome for a in w.agents.values()}
    persisting = sum(1 for g in living if T_BURN < first_seen.get(g, 0.) <= T_LAST_NEW)
    new_sampled = sum(1 for g, f in first_seen.items() if T_BURN < f <= T_LAST_NEW)
    peak_post = max(pops[int(T_BURN / DT):] or [0])
    return dict(arm=arm, S=S, seed=seed, cap=cap, alive=len(w.agents), survived=bool(w.agents),
                births_window=births_at[T_LAST_NEW] - births_at[T_BURN], births_total=w.cnt['birth'],
                persisting=persisting, new_sampled=new_sampled, cap_first=cap_first, cap_events=w.cnt['population_cap'],
                meltdowns=w.cnt['meltdown'], deaths=w.cnt['death'], fissions=w.cnt['fission'],
                opmut=w.cnt['opcode_mutation'], actions=w.actions, pops=pops)


def _job(a):
    return run_cell(*a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arms', default=','.join(ARMS))
    p.add_argument('--S', required=True, help='comma-separated S grid')
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--cap', type=int, default=1500)
    p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    Ss = [float(x) for x in a.S.split(',')]
    jobs = [(arm, S, seed, a.cap) for arm in a.arms.split(',') for S in Ss
            for seed in range(a.first_seed, a.first_seed + a.seeds)]
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        futs = [ex.submit(_job, j) for j in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if i % 100 == 0: print(f'{i}/{len(jobs)}', flush=True)
    rows.sort(key=lambda r: (r['arm'], r['S'], r['seed']))
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f:
        f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
