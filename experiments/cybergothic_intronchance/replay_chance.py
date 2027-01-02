"""Replay audit (added 2 January 2027, after the cohort; not part of the sealed file set): re-run 48 populations chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, os, random, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chance_run as R
if __name__ == '__main__':
    rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
    pick = random.Random('intron-chance-1-replay-audit-v1').sample(rows, 48)
    bad = 0
    with ProcessPoolExecutor(4) as ex:
        for r, again in zip(pick, ex.map(R.run_seed, [r['seed'] for r in pick], chunksize=2)):
            if json.dumps(again, sort_keys=True) != json.dumps(r, sort_keys=True): bad += 1; print('MISMATCH', r['seed'])
    print(f'replayed {len(pick)} seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
