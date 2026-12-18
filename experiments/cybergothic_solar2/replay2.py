"""Replay audit: re-run 48 cells chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from confirm2 import run_cell
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
pick = random.Random('solar-2-replay-audit-v1').sample(rows, 48)
bad = 0
for r in pick:
    again = run_cell(r['arm'], r['S'], r['seed'], r['cap'], r['g'], None if abs(r['feedback_gain'] - 1.35) < 1e-12 else r['feedback_gain'])
    if json.dumps(again, sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['arm'], r['S'], r['seed'])
print(f'replayed 48 cells, {bad} mismatches'); sys.exit(1 if bad else 0)
