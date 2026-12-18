"""INTRON-RESID-2 gate.  On the first 12 eligible seeds of the sealed INTRON-RESID-1 results: (1) the D and ALL arms reproduce INTRON-RESID-1's event-log hashes;
(2) in CONLY only Chrono operations are ever executed, in ZONLY only Zino, in AONLY only invert and corrupt, and the three dangerous operations are never executed in any arm;
(3) CONLY differs from D (event hash) in at least 6 of the 12 populations."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resid2_world as W
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid', 'results', 'introresid1.json.xz'), 'rb').read())) if r['eligible']][:12]
ok, diff = True, 0
for r in ref:
    new = W.run_seed(r['seed'])
    a = all(new['arms'][f'{s}_{k}']['event_sha256'] == r['arms'][f'{s}_{k}']['event_sha256'] for s in W.STOPS for k in ('D', 'ALL'))
    b = True
    for s in W.STOPS:
        for k, fam in (('CONLY', W.CHRONO), ('ZONLY', W.ZINO), ('AONLY', W.AMPY2)):
            b &= set(new['arms'][f'{s}_{k}']['executed']) <= fam
        for k in W.SETS2: b &= not (set(new['arms'][f'{s}_{k}']['executed']) & W.DANGEROUS)
    diff += new['arms']['intact_CONLY']['event_sha256'] != new['arms']['intact_D']['event_sha256']
    print(r['seed'], 'D/ALL = RESID-1', a, '| executed sets within family', b); ok &= a and b
print('CONLY differs from D in', diff, 'of 12'); ok &= diff >= 6
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
