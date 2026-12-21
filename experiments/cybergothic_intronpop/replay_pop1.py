"""Replay audit: re-run 48 seeds chosen by a fixed rule and require records identical to the stored results."""
import json, lzma, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pop1_world as W
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
pick = random.Random('intron-pop-1-replay-audit-v1').sample(rows, 48)
bad = 0
for r in pick:
    if json.dumps(W.run_seed(r['seed']), sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['seed'])
print(f'replayed {len(pick)} seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
