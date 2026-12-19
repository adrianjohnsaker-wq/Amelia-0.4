"""INTRON-MECH-5 runner: one record per seed, written as one compressed file.  Topology from the environment (CG_TOPOLOGY)."""
import argparse, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mech5_world as M

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    with ProcessPoolExecutor(a.workers) as ex:
        rows = []
        for i, r in enumerate(ex.map(M.run_seed, range(a.first_seed, a.first_seed + a.seeds), chunksize=2), 1):
            rows.append(r)
            if i % 25 == 0: print(i, '/', a.seeds, flush=True)
    rows.sort(key=lambda r: r['seed'])
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f: f.write(lzma.compress(payload, preset=6))
    print('topology', M.T.MODE, 'eligible', sum(r['eligible'] for r in rows), 'of', len(rows))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())
