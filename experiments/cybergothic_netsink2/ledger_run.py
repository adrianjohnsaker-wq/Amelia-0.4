"""Run the rebuilt ledger world: schedules P2, P12, P48, STABLE x mirror 0/1 for each seed; one compressed record per seed."""
import argparse, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_world as LW
SCHEDULES = ('P2', 'P12', 'P48', 'STABLE')


def run_seed(seed):
    out = {'seed': seed, 'worlds': {}}
    for sch in SCHEDULES:
        for m in (0, 1):
            w = LW.run(seed, sch, m); o = LW.summarise(w); out['worlds'][f'{sch}_{m}'] = o
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True); a = p.parse_args()
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(run_seed, range(a.first_seed, a.first_seed + a.seeds), chunksize=2))
    rows.sort(key=lambda r: r['seed'])
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    open(a.output, 'wb').write(lzma.compress(payload, preset=6)); print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())
