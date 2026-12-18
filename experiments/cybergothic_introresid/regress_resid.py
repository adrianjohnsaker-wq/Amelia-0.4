"""Gate: for the first 12 eligible seeds from 188000001 (the INTRON-MECH-1 cohort seeds, used only for the gate), (1) the N arms reproduce INTRON-MECH-1's execute arms
event for event, (2) the D arms reproduce its suppress arms event for event, (3) in the ALL arms the recipient executes no operation, (4) DF, DZ, DC and DA suppress no operation outside
D plus fission, and (5) the ALL arms differ from the D arms in at least 6 of the 12 populations (the factor does something)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import resid_world as R
import mech_world as M
ok = True; n = 0; seed = 188000000; differ = 0
while n < 12:
    seed += 1
    r = R.run_seed(seed)
    if not r['eligible']: continue
    m = M.run_seed(seed, arms=('intact_execute', 'ruptured_execute', 'intact_suppress', 'ruptured_suppress'))
    a, b = r['arms'], m['arms']
    c1 = all(a[f'{s}_N']['event_sha256'] == b[f'{s}_execute']['event_sha256'] for s in R.STOPS)
    c2 = all(a[f'{s}_D']['event_sha256'] == b[f'{s}_suppress']['event_sha256'] for s in R.STOPS)
    c3 = all(not a[f'{s}_ALL']['executed'] for s in R.STOPS)
    c4 = all(set(a[f'{s}_{k}']['suppressed']) <= R.SETS[k] for s in R.STOPS for k in ('DF', 'DZ', 'DC', 'DA'))
    differ += any(a[f'{s}_ALL']['event_sha256'] != a[f'{s}_D']['event_sha256'] for s in R.STOPS)
    print(seed, 'N=MECH-execute', c1, '| D=MECH-suppress', c2, '| ALL executes none', c3, '| DF within D+fission', c4)
    ok &= c1 and c2 and c3 and c4; n += 1
ok &= differ >= 6
print('ALL differs from D in', differ, 'of 12'); print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
