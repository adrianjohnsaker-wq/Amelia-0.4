"""Replay audit: re-run 48 cells chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, sys, hashlib, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from confirm import run_cell
path = sys.argv[1]
rows = json.loads(lzma.decompress(open(path, 'rb').read()))
rng = random.Random('solar-1-replay-audit-v1')
pick = rng.sample(rows, 48)
bad = 0
for r in pick:
    again = run_cell(r['arm'], r['S'], r['seed'], r['cap'])
    if json.dumps(again, sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['arm'], r['S'], r['seed'])
print(f'replayed 48 cells, {bad} mismatches')
sys.exit(1 if bad else 0)
