"""Replay audit: re-run 24 eligible seeds chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resid6_world as W
rows = [r for r in json.loads(lzma.decompress(open(sys.argv[1], 'rb').read())) if r['eligible']]
pick = random.Random('intron-resid-6-replay-audit-v1').sample(rows, 24)
bad = 0
for r in pick:
    if json.dumps(W.run_seed(r['seed']), sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['seed'])
print(f'replayed {len(pick)} seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
