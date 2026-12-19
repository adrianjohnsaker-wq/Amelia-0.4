"""INTRON-RESID-6 gate.  Run twice, once under CG_TOPOLOGY=hybrid and once under canonical (run_cohort.sh does both).
hybrid:    on the first 12 eligible INTRON-RESID-1 seeds (195000001 on), the N, D and DC arms reproduce INTRON-RESID-1's sealed event-log hashes exactly (so the topology-carrying engine and
           this harness are the R6 trial that was already sealed);
both:      (1) in the DC arms the recipient executes no Chrono or dangerous operation, and in the PROPH arms nothing but prophecy; (2) the D arms suppress nothing outside the dangerous three;
           (3) the intact and ruptured arms differ in at least 8 of 12 populations (the stop does something), and PROPH differs from D in at least 8 of 12;
           (4) the topology the harness reports equals CG_TOPOLOGY.
canonical: the first 12 eligible seeds of 208090001 on."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import resid6_world as R
ok = True; n = 0; differ_stop = 0; differ_set = 0
ref = None
if R.TOPO.MODE == 'hybrid':
    ref = {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid', 'results', 'introresid1.json.xz'), 'rb').read())) if r['eligible']}
    seeds = sorted(ref)[:12]
else:
    seeds = None
seed = 208090000
while n < 12:
    if seeds is not None: s = seeds[n]
    else:
        seed += 1; s = seed
    r = R.run_seed(s)
    if not r['eligible']: continue
    a = r['arms']
    c0 = r['topology'] == os.environ.get('CG_TOPOLOGY', 'hybrid')
    c1 = all(not ({'overclock', 'shrapnel', 'catastrophe', 'freeze', 'replay', 'prophecy', 'delay', 'recall'} & set(a[f'{st}_DC']['executed'])) for st in R.STOPS) \
        and all(set(a[f'{st}_PROPH']['executed']) <= {'prophecy'} for st in R.STOPS)
    c2 = all(set(a[f'{st}_D']['suppressed']) <= R.DANGEROUS for st in R.STOPS)
    c3 = True
    if ref is not None:
        c3 = all(a[f'{st}_{k}']['event_sha256'] == ref[s]['arms'][f'{st}_{k}']['event_sha256'] for st in R.STOPS for k in ('N', 'D', 'DC'))
    differ_stop += any(a[f'intact_{k}']['event_sha256'] != a[f'ruptured_{k}']['event_sha256'] for k in R.SETS)
    differ_set += any(a[f'{st}_PROPH']['event_sha256'] != a[f'{st}_D']['event_sha256'] for st in R.STOPS)
    print(s, R.TOPO.MODE, '| topology reported', c0, '| DC/PROPH run only allowed ops', c1, '| D within dangerous', c2, '| matches INTRON-RESID-1 (hybrid)', c3)
    ok &= c0 and c1 and c2 and c3; n += 1
ok &= differ_stop >= 8 and differ_set >= 8
print('stop changes the trajectory in', differ_stop, 'of 12; PROPH differs from D in', differ_set, 'of 12'); print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
