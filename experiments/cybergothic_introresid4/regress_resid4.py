"""INTRON-RESID-4 gate.  On the first 12 eligible seeds of the sealed INTRON-RESID-2 results: (1) intact_CONLY, ruptured_CONLY, intact_ALL and ruptured_ALL reproduce
INTRON-RESID-2's event-log hashes; (2) with a cap larger than any count (10**9) the capped arm reproduces ruptured_CONLY's hash; (3) with the registered cap the capped
arm executes at most n Chrono operations, n being the intact arm's number; (4) with cap 0 the capped arm executes no Chrono operation; (5) the registered cap binds
(capped differs from uncapped by event hash) in at least 4 of the 12."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resid4_world as W
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid2', 'results', 'introresid2.json.xz'), 'rb').read())) if r['eligible']][:12]
ok, binds = True, 0
for r in ref:
    new = W.run_seed(r['seed'])
    a = all(new['arms'][k]['event_sha256'] == r['arms'][k]['event_sha256'] for k in ('intact_CONLY', 'ruptured_CONLY', 'intact_ALL', 'ruptured_ALL'))
    big = W.run_seed(r['seed'], cap_override=10 ** 9)['arms']
    b = big['ruptured_CAP']['event_sha256'] == big['ruptured_CONLY']['event_sha256']
    n = new['arms']['intact_CONLY']['chrono_executed']
    c = sum(new['arms']['ruptured_CAP']['executed'].get(o, 0) for o in W.CHRONO) <= n
    zero = W.run_seed(r['seed'], cap_override=0)['arms']['ruptured_CAP']
    d = sum(zero['executed'].get(o, 0) for o in W.CHRONO) == 0
    binds += new['arms']['ruptured_CAP']['event_sha256'] != new['arms']['ruptured_CONLY']['event_sha256']
    print(r['seed'], 'anchors = RESID-2', a, '| huge cap = uncapped', b, '| capped <= n', c, '| cap 0 runs none', d); ok &= a and b and c and d
print('registered cap binds in', binds, 'of 12'); ok &= binds >= 4
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
