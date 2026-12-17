"""Gate: the INTRON-CHANCE-1 loop reproduces the frozen digit_study.run_seed (R5) exactly: event-log hashes in all four parser modes on three seeds,
and the uniform-null estimator is correct on constructed genomes (a genome one digit from closing an intron has a positive probability;
a genome with no 60 has probability 0)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chance_run as C
D = C.D
ok = True
for seed in (189099901, 189099902, 189099903):
    mine = C.run_seed(seed)
    ref = D.run_seed(seed)
    for m in D.MODES:
        same = mine['modes'][m]['event_sha256'] == ref['results'][m]['event_sha256']
        ok &= same
        if not same: print('MISMATCH', seed, m)
# constructed checks: '6' '0' ... '0' '8' -> a single substitution 8 -> 9 closes an intron
g = '16050123456780'            # contains 60 at positions 1-2? '1','6','0','5'... : '60' then later '08' at the end
assert C.spans(g) == set(), C.spans(g)
g2 = '1605012345670' + '9'
assert C.spans(g2), 'constructed intron not recognised'
p0 = C.uniform_probability('1111111111', 'x'); assert p0 == 0.0
p1 = C.uniform_probability('160501234567008', 'x')
print('p(no 60) =', p0, ' p(near-intron) =', p1)
ok &= p1 > 0
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
