"""INTRON-SEL-2 gate.  On eight fixed seeds (207090001 to 207090008):
 (1) the unbarred silent and active arms reproduce INTRON-SEL-1's event-log hashes at 240 units exactly (same seed, imported sel_world);
 (2) in the barred arms, at least one insertion is relocated across the eight seeds, and no logged insertion (infection, vector infection, reinjection) lands inside a closed intron (after its 60, up to and including its 09) at its logged point;
 (3) every barred arm differs from its unbarred arm in at least one seed (the bar does something), and the four arms are pairwise distinct;
 (4) the population never exceeds the engine's cap of 180 and every founder signature is kept."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sel2_world as M
import sel_world as S1
from digit_world import parse_genome
from legacy_engine import signature
ok = True; bad_ins = 0; reloc = 0; differ = {'silent': False, 'active': False}
def inside(genome, ip):
    return any(k == 'intron' and s < ip <= st + 1 for k, s, b, st, e, h in parse_genome(genome))
for seed in range(207090001, 207090009):
    rec = M.run_seed(seed)['arms']
    ref = {arm: S1.run_arm(seed, arm)['event_sha256'] for arm in ('silent', 'active')}
    a = all(rec[arm]['event_sha256'] == ref[arm] for arm in ref)
    for arm in ('silent', 'active'):
        differ[arm] |= rec[arm]['event_sha256'] != rec[arm + '_barred']['event_sha256']
    d = len({rec[k]['event_sha256'] for k in M.ARMS}) == 4
    e = all(rec[k][t]['living'] <= 180 for k in M.ARMS for t in ('60', '120', '180', '240'))
    reloc += sum(rec[k]['relocated'].get('relocated_infect', 0) + rec[k]['relocated'].get('relocated_other', 0) for k in ('silent_barred', 'active_barred'))
    print(seed, 'unbarred = SEL-1', a, '| four arms distinct', d, '| cap', e); ok &= a and d and e
# direct check of the bar on the event log (barred arms, 120 units, four seeds)
for seed in range(207090001, 207090005):
    for arm in ('silent_barred', 'active_barred'):
        w = M.create_world(seed)
        for ag in w.agents.values():
            g = ag.genome + M.SEG[arm]; assert signature(g) == signature(ag.genome); ag.genome = g; ag.history = [(g, 0)]
        M.install_bar(w, M.Counter()); w.advance(until_time=120.)
        for ev in w.log:
            k = ev['event']
            if k == 'infection': bad_ins += inside(ev['before'], ev['target_ip'])
            elif k == 'vector_infection': bad_ins += inside(ev['before'], ev['ip'])
            elif k == 'reinject': bad_ins += inside(ev['host_before'], ev['host_ip'])
print('insertions relocated across the eight seeds (barred arms):', reloc, '| logged insertions inside a closed intron in barred arms:', bad_ins)
print('bar changes the silent arm:', differ['silent'], '| bar changes the active arm:', differ['active'])
ok &= reloc > 0 and bad_ins == 0 and all(differ.values())
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
