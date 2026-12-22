"""INTRON-LOOP-1 cohort runner.  Topology from CG_TOPOLOGY.  Resumable: finished blocks of 50 seeds are kept in <output>.parts/ and merged at the end."""
import argparse, json, lzma, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop_world as L
BLOCK = 50


def one(job):
    return L.run_seed(job[0], extra=job[1])


def dump(obj, path):
    with open(path + '.tmp', 'wb') as f: f.write(lzma.compress(json.dumps(obj, separators=(',', ':'), sort_keys=True).encode()))
    os.replace(path + '.tmp', path)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--first-seed', type=int, required=True); ap.add_argument('--seeds', type=int, required=True)
    ap.add_argument('--extra', type=int, default=0); ap.add_argument('--workers', type=int, default=os.cpu_count()); ap.add_argument('--output', required=True)
    a = ap.parse_args(); t = time.time(); parts = a.output + '.parts'; os.makedirs(parts, exist_ok=True)
    jobs = [(a.first_seed + i, i < a.extra) for i in range(a.seeds)]
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        for k in range(0, len(jobs), BLOCK):
            path = os.path.join(parts, f'{jobs[k][0]}.json.xz')
            if os.path.exists(path): block = json.loads(lzma.decompress(open(path, 'rb').read()))
            else: block = list(ex.map(one, jobs[k:k + BLOCK])); dump(block, path)
            assert [r['seed'] for r in block] == [j[0] for j in jobs[k:k + BLOCK]]
            rows += block; print(len(rows), 'seeds', round(time.time() - t), 's', flush=True)
    dump(rows, a.output); print('done', len(rows), round(time.time() - t), 's')
