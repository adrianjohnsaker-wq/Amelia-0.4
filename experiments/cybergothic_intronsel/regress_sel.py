"""INTRON-SEL-1 gate.  On eight fixed seeds (203090001 to 203090008):
 (1) the bare arm reproduces the unmodified ecology exactly (event-log hash at 240 units equals that of create_world run with no intervention);
 (2) every founder's signature is unchanged by each segment, in every arm (the harness asserts this; the gate re-checks it on the founders it builds);
 (3) at time 0 at least 95% of the silent arm's segment digits are silent and at least 99% of the active arm's run (read with the interpreter's own decode);
 (4) the silent and active arms are different worlds (event hashes differ) and the second-body arms differ from the first-body arms;
 (5) the population never exceeds the engine's cap of 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sel_world as S
from digit_world import decode
from legacy_engine import signature
ok = True
seeds = range(203090001, 203090009)
silent = run = total = total_a = 0
for seed in seeds:
    w0 = S.create_world(seed); w0.advance(until_time=240.); ref = S.digest(w0.log)
    rec = S.run_seed(seed)['arms']
    a = rec['bare']['event_sha256'] == ref
    b = True
    for arm in ('silent', 'active', 'silent2', 'active2'):
        w = S.create_world(seed)
        for ag in w.agents.values():
            g = ag.genome + S.SEGMENTS[arm]; b &= signature(g) == signature(ag.genome)
            seg = range(len(ag.genome), len(g)); n = len(seg)
            ns = sum(decode(g, j, 5, 'self')['nop'] for j in seg)
            if arm == 'silent': silent += ns; total += n
            if arm == 'active': run += n - ns; total_a += n
    d = len({rec[k]['event_sha256'] for k in S.ARMS}) == 5
    e = all(rec[k][t]['living'] <= 180 for k in S.ARMS for t in ('60', '120', '180', '240'))
    print(seed, 'bare = unmodified', a, '| signatures kept', b, '| five arms distinct', d, '| cap respected', e); ok &= a and b and d and e
print('silent arm: %.1f%% of segment digits silent at t0; active arm: %.1f%% run' % (100 * silent / total, 100 * run / total_a))
ok &= silent / total >= 0.95 and run / total_a >= 0.99
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
