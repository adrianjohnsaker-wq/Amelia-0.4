"""INTRON-CLOSE-1 gate (run once per topology; CG_TOPOLOGY set before the call).  Seeds: hybrid, the first eligible seeds of INTRON-RESID-1's sealed results; canonical,
the first eligible seeds from 214090001 upward.  24 seeds, extended up to 72 until each binding condition (6) is met.
 (1) [hybrid] the N and D arms (intact and ruptured) reproduce INTRON-RESID-1's sealed event-log hashes (so the free-running arms are that harness); [canonical] the topology reported equals CG_TOPOLOGY;
 (2) N arms suppress nothing; D arms suppress only overclock, shrapnel and catastrophe and execute none of them;
 (3) NK and DNK: no recipient death by failed prophecy; where the standard arm (N, D) had no failed forecast of the recipient, the NK/DNK arm reproduces its hash;
 (4) CAP: a cap of 10**9 reproduces ruptured_N (CAPN) and ruptured_D (CAPD); a cap of 0 leaves no prophecy executed; the registered cap leaves at most n_N, n_D;
 (5) stop digits are 09 (intact) and 00 (ruptured) in every arm;
 (6) binding, over the seeds examined: NK differs from N and DNK from D in at least one intact and one ruptured recipient each; CAPN differs from ruptured_N and CAPD from ruptured_D in at least 3 each."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import close_world as W
DANGER = ('overclock', 'shrapnel', 'catastrophe')
topo = os.environ.get('CG_TOPOLOGY', 'hybrid')
if topo == 'hybrid':
    ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid', 'results', 'introresid1.json.xz'), 'rb').read())) if r['eligible']][:72]
else:
    ref = []; sd = 214090000
    while len(ref) < 72:
        sd += 1
        if W.run_seed(sd, arms=('intact_N',))['eligible']: ref.append({'seed': sd})
ok = True; need = lambda b: all(b[k] >= 1 for k in b if k != 'cap') and b['capN'] >= 3 and b['capD'] >= 3
bind = {'NK_intact': 0, 'NK_ruptured': 0, 'DNK_intact': 0, 'DNK_ruptured': 0, 'capN': 0, 'capD': 0}
for i, r in enumerate(ref):
    if i >= 24 and need(bind): break
    new = W.run_seed(r['seed']); A = new['arms']
    a = new['topology'] == topo and (topo != 'hybrid' or all(A[k]['event_sha256'] == r['arms'][k]['event_sha256'] for k in ('intact_N', 'ruptured_N', 'intact_D', 'ruptured_D')))
    b = all(A[s + '_N']['suppressed'] == {} and A[s + '_NK']['suppressed'] == {} for s in ('intact', 'ruptured')) and \
        all(set(A[s + k]['suppressed']) <= set(DANGER) and not any(A[s + k]['executed'].get(o, 0) for o in DANGER) for s in ('intact_', 'ruptured_') for k in ('D', 'DNK'))
    c = all(A[s + '_' + k]['failed_prophecy_deaths'] == 0 for s in ('intact', 'ruptured') for k in ('NK', 'DNK'))
    for s in ('intact', 'ruptured'):
        for std, nk in (('N', 'NK'), ('D', 'DNK')):
            same = A[f'{s}_{nk}']['event_sha256'] == A[f'{s}_{std}']['event_sha256']
            bind[f'{nk}_{s}'] += not same
            if A[f'{s}_{std}']['forecast_failures'] == 0 and not same: c = False
    d = True; e = True; f = True
    for key, std in (('CAPN', 'N'), ('CAPD', 'D')):
        big = W.run_seed(r['seed'], cap_override=10 ** 9, arms=(f'ruptured_{std}', f'ruptured_{key}'))['arms']
        d &= big[f'ruptured_{key}']['event_sha256'] == big[f'ruptured_{std}']['event_sha256']
        zero = W.run_seed(r['seed'], cap_override=0, arms=(f'ruptured_{key}',))['arms'][f'ruptured_{key}']
        e &= zero['executed'].get('prophecy', 0) == 0
        f &= A[f'ruptured_{key}']['executed'].get('prophecy', 0) <= A[f'intact_{std}']['prophecy_executed']
        bind['cap' + std] += A[f'ruptured_{key}']['event_sha256'] != A[f'ruptured_{std}']['event_sha256']
    g = all(A[k]['stop_digits'] == ('09' if k.startswith('intact') else '00') for k in A)
    print(r['seed'], 'anchors', a, '| suppression sets', b, '| no failed-prophecy death under NK', c, '| huge cap = uncapped', d, '| cap 0 none', e, '| capped <= n', f, '| stop digits', g,
          '| n_N', A['intact_N']['prophecy_executed'], 'n_D', A['intact_D']['prophecy_executed'])
    ok &= a and b and c and d and e and f and g
print('binding:', bind); ok &= need(bind)
print('topology', topo); print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
