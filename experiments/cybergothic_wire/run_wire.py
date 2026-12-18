"""WIRE-1 runner: SOLAR-2's measures (confirm2.run_cell, FullSolarWorld) with the wiring arms of wire_graph.  Records one row per (arm, S, seed)."""
import argparse, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar2'))
import confirm2 as C
import graph_control as GC
import wire_graph as W


def graph_for(arm, seed):
    return GC.as_adjacency(W.build(arm, seed))      # canonical included, as an explicit graph (gate: identical to SOLAR-2's graph=None)


C.graph_for = graph_for


def _job(a): return C.run_cell(*a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arms', default='canonical,closed,syz_kept,syz_broken'); p.add_argument('--S', required=True)
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--cap', type=int, default=1500); p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    Ss = [float(x) for x in a.S.split(',')]
    jobs = [(arm, S, seed, a.cap) for arm in a.arms.split(',') for S in Ss for seed in range(a.first_seed, a.first_seed + a.seeds)]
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
