"""INTRON-MECH-4 gate (once per topology, CG_TOPOLOGY set before the call).  On the first 12 eligible seeds of the sealed INTRON-MECH-3 results for that topology:
 (1) the D arms (natural_D, active_D) reproduce MECH-3's event-log hashes exactly;
 (2) in the DNK arms the founder never dies of a failed forecast; where a DNK arm records a non-lethal failure it differs from its D arm (the switch binds), and where it records none it is identical to its D arm (event hash);
 (3) across the 12 populations at least one non-lethal failure is recorded in a DNK arm or the gate is run on further eligible seeds (the next 12, then the next, up to 60) until one is."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mech4_world as M
topo = os.environ['CG_TOPOLOGY']
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_intronmech3', 'results', f'intronmech3_{topo}.json.xz'), 'rb').read())) if r['eligible']][:60]
ok = True; nonlethal = 0; checked = 0
for i, r in enumerate(ref):
    if i >= 12 and nonlethal: break
    new = M.run_seed(r['seed']); A = new['arms']; checked += 1
    a = i >= 12 or (A['natural_D']['event_sha256'] == r['arms']['natural_D']['event_sha256'] and A['active_D']['event_sha256'] == r['arms']['active_D']['event_sha256'])
    b = all(A[f'{x}_DNK']['death_cause'] != 'failed_prophecy' for x in ('natural', 'active'))
    c = True
    for x in ('natural', 'active'):
        nl = A[f'{x}_DNK']['nonlethal_failures']; nonlethal += nl
        same = A[f'{x}_DNK']['event_sha256'] == A[f'{x}_D']['event_sha256']
        c &= (same if nl == 0 else not same)
    print(r['seed'], 'D = MECH-3', a, '| no failed-forecast death in DNK', b, '| switch binds exactly when a failure was recorded', c); ok &= a and b and c
print('topology', topo, '| populations checked', checked, '| non-lethal failures recorded', nonlethal); ok &= nonlethal > 0
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
