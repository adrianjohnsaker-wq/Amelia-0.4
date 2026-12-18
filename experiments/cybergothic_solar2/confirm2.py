"""SOLAR-2 runner: SOLAR-1's measures (confirm.run_cell) on the full ecology (FullSolarWorld).  Arms: canonical, closed, open, placebo_outside, placebo_entrance.
Graph generators are SOLAR-1's (graph_control) and PLACEBO-1's (placebo_graph), imported unchanged."""
import argparse, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_placebo'))
from full_solar_world import FullSolarWorld, Config, Entropy
import graph_control as GC
import placebo_graph as PG

T_END, T_BURN, T_LAST_NEW, DT = 300., 100., 250., 5.
NEW_ARMS = {'placebo_outside': 'outside', 'placebo_entrance': 'entrance'}


def graph_for(arm, seed):
    if arm == 'canonical':
        return None
    closed, _ = GC.closed_graph(seed)
    if arm == 'closed':
        return GC.as_adjacency(closed)
    if arm == 'open':
        return GC.as_adjacency(GC.open_graph(closed, seed)[0])
    return GC.as_adjacency(PG.placebo_graph(closed, seed, NEW_ARMS[arm])[0])


def run_cell(arm, S, seed, cap, g=0.15, feedback_gain=None):
    w = FullSolarWorld(Config(seed=seed, actions=5_000_000, max_agents=cap), Entropy('seeded', seed), S=S, g=g,
                       graph=graph_for(arm, seed), feedback_gain=feedback_gain)
    first_seen, pops, cap_first, births_at = {}, [], None, {}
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
        if t in (T_BURN, T_LAST_NEW):
            births_at[t] = w.cnt['birth']
        if not w.agents:                         # extinction is absorbing (reconstitution off)
            pops += [0] * (n - k)
            births_at.setdefault(T_BURN, w.cnt['birth']); births_at.setdefault(T_LAST_NEW, w.cnt['birth'])
            break
    living = {a.genome for a in w.agents.values()}
    persisting = sum(1 for gm in living if T_BURN < first_seen.get(gm, 0.) <= T_LAST_NEW)
    new_sampled = sum(1 for gm, f in first_seen.items() if T_BURN < f <= T_LAST_NEW)
    return dict(arm=arm, S=S, seed=seed, cap=cap, g=g, feedback_gain=w.feedback_gain, alive=len(w.agents), survived=bool(w.agents),
                births_window=births_at[T_LAST_NEW] - births_at[T_BURN], births_total=w.cnt['birth'], persisting=persisting,
                new_sampled=new_sampled, cap_first=cap_first, cap_events=w.cnt['population_cap'], meltdowns=w.cnt['meltdown'],
                deaths=w.cnt['death'], fissions=w.cnt['fission'], flights=w.cnt['flight'], catastrophes=w.cnt['ampy_feedback'],
                opmut=w.cnt['opcode_mutation'], actions=w.actions, pops=pops)


def _job(a): return run_cell(*a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arms', default='canonical,closed,open'); p.add_argument('--S', required=True)
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--g', type=float, default=0.15); p.add_argument('--feedback-gain', type=float, default=None)
    p.add_argument('--cap', type=int, default=1500); p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    Ss = [float(x) for x in a.S.split(',')]
    jobs = [(arm, S, seed, a.cap, a.g, a.feedback_gain) for arm in a.arms.split(',') for S in Ss for seed in range(a.first_seed, a.first_seed + a.seeds)]
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        futs = [ex.submit(_job, j) for j in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if i % 100 == 0: print(f'{i}/{len(jobs)}', flush=True)
    rows.sort(key=lambda r: (r['arm'], r['S'], r['seed']))
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f: f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
