"""GAIN-1 runner.  Uses the frozen SOLAR-1 runner (confirm.run_cell) unchanged; only the feedback gain g (the heat-to-clock coupling, native 0.15) varies.
Records carry the extra key 'g'.  Arms: canonical, closed, open (SOLAR-1's own graph arms)."""
import argparse, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import confirm as C


def run_cell(arm, S, seed, cap, g):
    C.G_NATIVE = g                       # run_cell reads this module global; g = 0.15 reproduces SOLAR-1 exactly
    r = C.run_cell(arm, S, seed, cap)
    r['g'] = g
    return r


def _job(a):
    return run_cell(*a)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arms', default='closed,open'); p.add_argument('--g', required=True); p.add_argument('--S', required=True)
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--cap', type=int, default=1500); p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    gs = [float(x) for x in a.g.split(',')]; Ss = [float(x) for x in a.S.split(',')]
    jobs = [(arm, S, seed, a.cap, g) for g in gs for arm in a.arms.split(',') for S in Ss for seed in range(a.first_seed, a.first_seed + a.seeds)]
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        futs = [ex.submit(_job, j) for j in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if i % 200 == 0: print(i, '/', len(jobs), flush=True)
    rows.sort(key=lambda r: (r['g'], r['arm'], r['S'], r['seed']))
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f: f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
