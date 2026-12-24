"""BASE-1 gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (215090001 to 215090008):
 (0) the arms are natural, cut, inert, nosalvage, cutboth;
 (1) the natural arm reproduces the unmodified ecology exactly (event-log hash at 240 units equals that of INTRON-SEL-1's bare arm, same seed);
 (2) in the cut arm no corpse is fermented, mutated, spliced into a host or scavenged (no ferment, necrotic_mutation, reinject or scavenge event) while corpses are still made;
 (3) in the inert arm no necrotic mutation occurs while corpses are still spliced into hosts (reinject events > 0 across the eight seeds);
 (3b) in nosalvage and cutboth no ampy_salvage event occurs while meltdowns still occur, and natural has salvage events; cutboth also has no reinjection;
 (4) the natural arm has reinjections and necrotic mutations; the three arms are pairwise distinct in every seed; the population never exceeds the engine's cap of 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bm_world as B, sel_world as S
ok = True; nat_re = inert_re = 0
for seed in range(215090001, 215090009):
    rec = B.run_seed(seed)['arms']
    a = rec['natural']['event_sha256'] == S.run_arm(seed, 'bare')['event_sha256']
    ev = {}
    for arm in B.ARMS:
        w = B.build(seed, arm); w.advance(until_time=240.); ev[arm] = w.count
    b = all(ev['cut'][k] == 0 for k in ('ferment', 'necrotic_mutation', 'reinject', 'scavenge')) and ev['cut']['corpse'] > 0
    c = ev['inert']['necrotic_mutation'] == 0 and ev['inert']['corpse'] > 0; inert_re += ev['inert']['reinject']
    nat_re += ev['natural']['reinject']
    f = ev['nosalvage']['ampy_salvage'] == 0 and ev['cutboth']['ampy_salvage'] == 0 and ev['nosalvage']['meltdown'] > 0 and ev['cutboth']['reinject'] == 0 and ev['natural']['ampy_salvage'] > 0
    d = f and len({rec[k]['event_sha256'] for k in B.ARMS}) == 5 and ev['natural']['necrotic_mutation'] > 0
    e = all(rec[k][t]['living'] <= 180 for k in B.ARMS for t in ('60', '120', '180', '240'))
    print(seed, 'natural = SEL-1 bare', a, '| cut inert of the dead', b, '| inert has no mutation', c, '| arms distinct', d, '| cap', e); ok &= a and b and c and d and e
ok &= inert_re > 0 and nat_re > 0
print('reinjections across the eight seeds: natural', nat_re, '| inert', inert_re)
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
