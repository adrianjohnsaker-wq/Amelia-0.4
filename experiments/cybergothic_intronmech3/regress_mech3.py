"""INTRON-MECH-3 gate (once per topology, CG_TOPOLOGY set before the call).  On the first 12 eligible seeds of the sealed INTRON-MECH-2 results for that topology:
 (1) the D arms (natural_D, active_D) reproduce MECH-2's natural_suppress and active_suppress event-log hashes (the set-based suppression is the same rule);
 (2) in the DC arms the founder executes no Chrono operation and no dangerous operation; in the PROPH arms it executes nothing but prophecy;
 (3) the forced-active arm differs from the natural arm (by event hash) in at least 8 of the 12 in the D set; PROPH differs from D in at least 8 of 12 (the sets bind)."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mech3_world as M
topo = os.environ['CG_TOPOLOGY']
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_intronmech_r7', 'results', f'intronmech2_{topo}.json.xz'), 'rb').read())) if r['eligible']][:12]
ok = True; act = 0; bind = 0
for r in ref:
    new = M.run_seed(r['seed']); A = new['arms']
    a = (A['natural_D']['event_sha256'] == r['arms']['natural_suppress']['event_sha256'] and A['active_D']['event_sha256'] == r['arms']['active_suppress']['event_sha256'])
    b = all(not (set(A[x]['executed']) & M.CHRONO) and not (set(A[x]['executed']) & M.DANGEROUS) for x in ('natural_DC', 'active_DC'))
    c = all(set(A[x]['executed']) <= {'prophecy'} for x in ('natural_PROPH', 'active_PROPH'))
    act += A['active_D']['event_sha256'] != A['natural_D']['event_sha256']
    bind += A['natural_PROPH']['event_sha256'] != A['natural_D']['event_sha256']
    print(r['seed'], 'D = MECH-2', a, '| DC runs no Chrono/dangerous', b, '| PROPH runs only prophecy', c); ok &= a and b and c
print('topology', topo, '| active differs from natural (D):', act, 'of 12 | PROPH differs from D:', bind, 'of 12')
ok &= act >= 8 and bind >= 8
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
