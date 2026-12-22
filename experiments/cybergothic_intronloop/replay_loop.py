"""Re-run the first 24 seeds of a cohort file and compare the whole record."""
import json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_loop import one
if __name__ == '__main__':
    rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))[:24]
    jobs = [(r['seed'], '60' in r['switch']) for r in rows]
    with ProcessPoolExecutor(os.cpu_count()) as ex: again = list(ex.map(one, jobs))
    same = sum(json.loads(json.dumps(a)) == r for a, r in zip(again, rows))
    print('replay', same, 'of', len(rows), 'identical'); sys.exit(0 if same == len(rows) else 1)
