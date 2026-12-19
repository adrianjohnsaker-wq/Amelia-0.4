"""INTRON-RET-1 gate.  On the first six INTRON-CHANCE-1 seeds (189000001 to 189000006, used only for the gate): the 120-unit event-log hashes of the `self` and `literal` modes equal INTRON-CHANCE-1's sealed
hashes; the 60-unit hash differs from the 120-unit one; the two modes are different worlds at 240; living hosts never exceed the cap of 180."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ret_run as R
ref = {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_intronchance', 'results', 'intronchance1.json.xz'), 'rb').read()))}
ok = True
for seed in range(189000001, 189000007):
    r = R.run_seed(seed); m = r['modes']
    a = all(m[k]['120']['event_sha256'] == ref[seed]['modes'][k]['event_sha256'] for k in R.MODES)
    b = all(m[k]['60']['event_sha256'] != m[k]['120']['event_sha256'] for k in R.MODES)
    c = m['self']['240']['event_sha256'] != m['literal']['240']['event_sha256']
    d = all(m[k][t]['living'] <= 180 for k in R.MODES for t in ('60', '120', '180', '240'))
    print(seed, '120-unit hashes = CHANCE-1', a, '| staged reading', b, '| modes differ at 240', c, '| cap', d); ok &= a and b and c and d
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
