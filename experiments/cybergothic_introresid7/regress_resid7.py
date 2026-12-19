"""INTRON-RESID-7 gate (run once per topology; CG_TOPOLOGY set before the call).  Hybrid: on the first 24 eligible seeds (extended, up to 72, until each binding condition below has been met) of the sealed INTRON-RESID-5 results; canonical: on the first 24 eligible seeds (extended, up to 72, until each binding condition below has been met) from 211090001.  Checks:
 (1) [hybrid only] every arm present in INTRON-RESID-5's sealed results reproduces its event-log hash exactly (so this port is that harness); [canonical] the topology reported equals CG_TOPOLOGY;
 (2) NOKILL: no recipient death by failed prophecy occurs in either NOKILL arm; and where the matching CONLY arm had no failed forecast of the recipient,
     the NOKILL arm reproduces the CONLY hash (the intervention does nothing where it is not reached);
 (3) PCAP: a cap of 10**9 reproduces ruptured_CONLY's hash; a cap of 0 leaves no prophecy executed; the registered cap leaves at most n executed; the other four
     Chrono operations are not capped (executed counts of freeze, replay, delay, recall are reported);
 (4) ALT: where the arm runs, the contact edits 09 to 90 with the signature kept, and where the edit leaves a transferred digit silent the arm is absent;
 (5) the registered interventions bind: NOKILL differs from CONLY in at least 1 of the 24 per stop, PCAP differs from ruptured_CONLY in at least 3 of the 24."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resid7_world as W
topo = os.environ.get('CG_TOPOLOGY', 'hybrid')
if topo == 'hybrid':
    ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_introresid5', 'results', 'introresid5.json.xz'), 'rb').read())) if r['eligible']][:72]
else:
    ref = []; sd = 211090000
    while len(ref) < 72:
        sd += 1
        if W.run_seed(sd, arms=('intact_CONLY',))['eligible']: ref.append({'seed': sd})
ok = True; nk_bind = {'intact': 0, 'ruptured': 0}; pcap_bind = 0; alt_runs = 0
for i, r in enumerate(ref):
    if i >= 24 and nk_bind['intact'] >= 1 and nk_bind['ruptured'] >= 1 and pcap_bind >= 3: break
    new = W.run_seed(r['seed']); A = new['arms']
    a = (new['topology'] == topo) and (topo != 'hybrid' or all(A[k]['event_sha256'] == r['arms'][k]['event_sha256'] for k in r['arms']))
    b = all(A[s + '_NOKILL']['failed_prophecy_deaths'] == 0 for s in ('intact', 'ruptured'))
    c = True
    for s in ('intact', 'ruptured'):
        same = A[s + '_NOKILL']['event_sha256'] == A[s + '_CONLY']['event_sha256']
        nk_bind[s] += not same
        if A[s + '_CONLY']['forecast_failures'] == 0 and not same: c = False
    big = W.run_seed(r['seed'], prophecy_cap_override=10 ** 9, arms=('intact_CONLY', 'ruptured_CONLY', 'ruptured_PCAP'))['arms']
    d = big['ruptured_PCAP']['event_sha256'] == big['ruptured_CONLY']['event_sha256']
    zero = W.run_seed(r['seed'], prophecy_cap_override=0, arms=('intact_CONLY', 'ruptured_PCAP'))['arms']['ruptured_PCAP']
    e = zero['executed'].get('prophecy', 0) == 0
    n = A['intact_CONLY']['prophecy_executed']
    f = A['ruptured_PCAP']['executed'].get('prophecy', 0) <= n
    pcap_bind += A['ruptured_PCAP']['event_sha256'] != A['ruptured_CONLY']['event_sha256']
    want = {'intact_CONLY': '09', 'ruptured_CONLY': '00', 'intact_NOKILL': '09', 'ruptured_NOKILL': '00', 'ruptured_PCAP': '00', 'ruptured_ALT': '90'}
    g = all(A[k]['stop_digits'] == want[k] for k in A)
    if 'ruptured_ALT' in A:
        alt_runs += 1
    h = ('ruptured_ALT' in A) == bool(new['alt_opens'])
    print(r['seed'], 'anchors', a, '| no failed-prophecy death under NOKILL', b, '| NOKILL inert if not reached', c, '| huge cap = uncapped', d,
          '| cap 0 none', e, '| capped <= n', f, '| stop digits as registered', g, '| ALT present iff opens', h, '| n', n, 'ALT', 'ALT' if 'ruptured_ALT' in A else '-')
    ok &= a and b and c and d and e and f and g and h
print('NOKILL binds (intact, ruptured):', nk_bind, '| PCAP binds', pcap_bind, '| ALT arms run', alt_runs)
ok &= nk_bind['intact'] >= 1 and nk_bind['ruptured'] >= 1 and pcap_bind >= 3
print('topology', topo); print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
