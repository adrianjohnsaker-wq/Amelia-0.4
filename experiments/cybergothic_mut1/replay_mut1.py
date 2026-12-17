"""Replay audit: re-run 48 worlds chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mut1_run import run_cell
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
pick = random.Random('mut1-replay-audit-v1').sample(rows, 48)
bad = 0
for r in pick:
    again = run_cell(r['arm'], r['S'], r['base'], r['K'], r['seed'], r['cap'])
    if json.dumps(again, sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['arm'], r['S'], r['base'], r['K'], r['seed'])
print(f'replayed 48 worlds, {bad} mismatches')
sys.exit(1 if bad else 0)
