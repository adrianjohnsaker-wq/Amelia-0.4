"""PLACEBO-1 runner.  Uses the frozen SOLAR-1 runner (confirm.run_cell) unchanged; only the graph for the two new arms differs.
Arms: closed, open (SOLAR-1's own, used for the regression gate and replay), placebo_outside, placebo_entrance."""
import argparse, json, lzma, os, sys, hashlib
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placebo_graph as PG
import graph_control as GC
import confirm as C

NEW_ARMS = {'placebo_outside': 'outside', 'placebo_entrance': 'entrance'}
_orig_graph_for = C.graph_for


def graph_for(arm, seed):
    if arm in NEW_ARMS:
        closed, _ = GC.closed_graph(seed)
        return GC.as_adjacency(PG.placebo_graph(closed, seed, NEW_ARMS[arm])[0])
    return _orig_graph_for(arm, seed)


C.graph_for = graph_for


def run_cell(arm, S, seed, cap):
    return C.run_cell(arm, S, seed, cap)


def _job(a):
    return run_cell(*a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arms', default='placebo_outside,placebo_entrance')
    p.add_argument('--S', required=True)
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
            if i % 100 == 0: print(i, '/', len(jobs), flush=True)
    rows.sort(key=lambda r: (r['arm'], r['S'], r['seed']))
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f:
        f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
