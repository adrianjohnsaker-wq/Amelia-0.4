"""INTRON-MECH-5 gate (once per topology, CG_TOPOLOGY set before the call).  On the first 24 eligible seeds of the sealed INTRON-MECH-3 results for that topology:
 (1) natural_D and active_D reproduce MECH-3's event-log hashes exactly;
 (2) a cap of 10**9 reproduces active_D's hash; a cap of 0 leaves no prophecy operation executed by the founder; the registered cap leaves at most n executed, n being natural_D's count;
 (3) the other four Chrono operations are not capped (their executed counts are reported); the cap binds (active_PCAP differs from active_D by event hash) in at least 3 of the 24."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mech5_world as M
topo = os.environ['CG_TOPOLOGY']
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_intronmech3', 'results', f'intronmech3_{topo}.json.xz'), 'rb').read())) if r['eligible']][:24]
ok = True; bind = 0
for r in ref:
    new = M.run_seed(r['seed']); A = new['arms']
    a = A['natural_D']['event_sha256'] == r['arms']['natural_D']['event_sha256'] and A['active_D']['event_sha256'] == r['arms']['active_D']['event_sha256']
    big = M.run_seed(r['seed'], arms=('natural_D', 'active_D', 'active_PCAP'), cap_override=10 ** 9)['arms']
    b = big['active_PCAP']['event_sha256'] == big['active_D']['event_sha256']
    zero = M.run_seed(r['seed'], arms=('natural_D', 'active_PCAP'), cap_override=0)['arms']['active_PCAP']
    c = zero['executed'].get('prophecy', 0) == 0
    n = A['natural_D']['prophecy_executed']
    d = A['active_PCAP']['executed'].get('prophecy', 0) <= n
    bind += A['active_PCAP']['event_sha256'] != A['active_D']['event_sha256']
    others = {k: A['active_PCAP']['executed'].get(k, 0) for k in ('freeze', 'replay', 'delay', 'recall')}
    print(r['seed'], 'D arms = MECH-3', a, '| huge cap = uncapped', b, '| cap 0 none', c, '| capped <= n', d, '| n', n, '| other Chrono executed', others); ok &= a and b and c and d
print('topology', topo, '| cap binds in', bind, 'of', len(ref)); ok &= bind >= 3
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
