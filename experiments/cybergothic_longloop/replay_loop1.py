"""Replay audit: re-run 48 rows chosen by a fixed rule and require identical records."""
import json, lzma, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop1_run import run_job
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
pick = random.Random('loop1-replay-audit-v1').sample(rows, 48)
bad = 0
for r in pick:
    again = run_job(r['arm'], r['S0'], 'loop' if r['kind'] == 'replay' else r['kind'], r['LAM'], r['seed'])
    mine = [x for x in again if x['kind'] == r['kind']][0]
    if json.dumps(mine, sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['arm'], r['S0'], r['kind'], r['LAM'], r['seed'])
print(f'replayed 48 rows, {bad} mismatches')
sys.exit(1 if bad else 0)
