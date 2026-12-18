"""Replay audit: re-run 48 seeds chosen by a fixed rule (36 eligible, 12 ineligible where available) and require records identical to the stored results."""
import json, lzma, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resid_world as R
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
el = [r for r in rows if r['eligible']]; inel = [r for r in rows if not r['eligible']]
rng = random.Random('intron-resid-1-replay-audit-v1')
pick = rng.sample(el, min(36, len(el))) + rng.sample(inel, min(12, len(inel)))
bad = 0
for r in pick:
    if json.dumps(R.run_seed(r['seed']), sort_keys=True) != json.dumps(r, sort_keys=True):
        bad += 1; print('MISMATCH', r['seed'])
print(f'replayed {len(pick)} seeds, {bad} mismatches'); sys.exit(1 if bad else 0)
