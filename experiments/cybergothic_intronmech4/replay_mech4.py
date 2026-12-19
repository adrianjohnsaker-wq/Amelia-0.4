"""Replay audit: usage  replay_mech4.py TOPOLOGY RESULTS.  Re-runs 24 eligible seeds chosen by a fixed rule and requires records identical to the stored results."""
import json, lzma, os, random, sys
os.environ['CG_TOPOLOGY'] = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mech4_world as M
rows = [r for r in json.loads(lzma.decompress(open(sys.argv[2], 'rb').read())) if r['eligible']]
pick = random.Random('intron-mech-4-replay-audit-v1:' + sys.argv[1]).sample(rows, 24)
bad = 0
for r in pick:
    if json.dumps(M.run_seed(r['seed']), sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['seed'])
print(f'topology {sys.argv[1]}: replayed 24 seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
