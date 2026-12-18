"""INTRON-RESID-3 gate.  On the first 12 eligible seeds of the sealed INTRON-RESID-2 results: (1) the CONLY arms reproduce INTRON-RESID-2's event-log hashes;
(2) in each single-operation arm only that operation is ever executed, and in each NO arm only the other four Chrono operations are executed, never the left-out one;
the dangerous three are never executed; (3) in at least 6 of the 12 populations some NO arm differs from CONLY by event hash."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resid3_world as W
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid2', 'results', 'introresid2.json.xz'), 'rb').read())) if r['eligible']][:12]
ok, diff = True, 0
for r in ref:
    new = W.run_seed(r['seed'])
    a = all(new['arms'][f'{s}_CONLY']['event_sha256'] == r['arms'][f'{s}_CONLY']['event_sha256'] for s in W.STOPS)
    b = True
    for s in W.STOPS:
        for k, op in W.OPS.items():
            b &= set(new['arms'][f'{s}_{k}']['executed']) <= {op}
            b &= set(new['arms'][f'{s}_NO{k}']['executed']) <= (W.CHRONO - {op})
        for k in W.SETS3: b &= not (set(new['arms'][f'{s}_{k}']['executed']) & W.R.DANGEROUS)
    diff += any(new['arms']['intact_NO' + k]['event_sha256'] != new['arms']['intact_CONLY']['event_sha256'] for k in W.OPS)
    print(r['seed'], 'CONLY = RESID-2', a, '| executed sets within family', b); ok &= a and b
print('some NO arm differs from CONLY in', diff, 'of 12'); ok &= diff >= 6
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
