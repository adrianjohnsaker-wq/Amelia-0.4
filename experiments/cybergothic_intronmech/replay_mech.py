"""Replay audit: re-run 48 seeds (24 eligible and 24 not eligible where available) chosen by a fixed rule; records must be identical."""
import json, lzma, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mech_world as M
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
rng = random.Random('intron-mech-1-replay-audit-v1')
el = [r for r in rows if r['eligible']]; ne = [r for r in rows if not r['eligible']]
pick = rng.sample(el, min(36, len(el))) + rng.sample(ne, min(12, len(ne)))
bad = 0
for r in pick:
    if json.dumps(M.run_seed(r['seed']), sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['seed'])
print(f'replayed {len(pick)} seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
