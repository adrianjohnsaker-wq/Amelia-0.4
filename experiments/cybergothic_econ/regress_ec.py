"""ECON-RET gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (219090001 to 219090008):
 (1) natural, sil_on and act_on reproduce INTRON-SEL-1's bare, silent and active arms exactly (event-log hash at 240 units): the module's own ferment and the tail insertion change nothing;
 (2) the cut arms (sil_cut, act_cut, cut) make corpses but no reinjections and no necrotic mutations;
 (3) random: at least 70% of payloads differ from the corpse's own first four digits; scramble: every payload is a permutation of them and at least 40% differ in order; living: at least 70% differ from the corpse's own and all have the corpse's payload length;
 (4) dose: summed over the eight seeds, each of random, scramble, living, same_fb and foreign_fb makes between 0.75 and 1.25 times natural's reinjections;
 (5) host lineage: foreign_fb splices into the dead agent's own lineage under 5% of the time; same_fb at least 5 points more often than natural; natural under 10%;
 (6) all eleven arms are pairwise distinct in every seed; the population never exceeds 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ec_world as E, sel_world as S
ok = True; reinj = {a: 0 for a in E.ARMS}; ec = {a: [] for a in E.ARMS}; neck = {a: 0 for a in E.ARMS}; corp = {a: 0 for a in E.ARMS}
for seed in range(219090001, 219090009):
    r = E.run_seed(seed)['arms']
    a = (r['natural']['event_sha256'] == S.run_arm(seed, 'bare')['event_sha256'] and r['sil_on']['event_sha256'] == S.run_arm(seed, 'silent')['event_sha256']
         and r['act_on']['event_sha256'] == S.run_arm(seed, 'active')['event_sha256'])
    d = len({r[k]['event_sha256'] for k in E.ARMS}) == len(E.ARMS) and all(r[k][t]['living'] <= 180 for k in E.ARMS for t in ('60', '120', '180', '240'))
    for arm in E.ARMS:
        w = E.build(seed, arm); w.advance(until_time=240.)
        reinj[arm] += w.count['reinject']; neck[arm] += sum(1 for e in w.log if e['event'] == 'necrotic_mutation'); corp[arm] += sum(1 for e in w.log if e['event'] == 'corpse')
        ec[arm] += getattr(w, 'ec', [])
    print(seed, 'tails and natural = SEL-1 arms', a, '| arms distinct and capped', d); ok &= a and d
c2 = all(reinj[k] == 0 and neck[k] == 0 and corp[k] > 0 for k in ('sil_cut', 'act_cut', 'cut'))
frac = lambda xs, f: sum(1 for x in xs if f(x)) / max(1, len(xs))
c3 = (frac(ec['random'], lambda x: x['payload'] != x['own']) >= .7 and all(sorted(x['payload']) == sorted(x['own']) for x in ec['scramble']) and frac(ec['scramble'], lambda x: x['payload'] != x['own']) >= .4
      and frac(ec['living'], lambda x: x['payload'] != x['own']) >= .7 and all(len(x['payload']) == len(x['own']) for x in ec['living']))
c4 = all(.75 < reinj[k] / reinj['natural'] < 1.25 for k in ('random', 'scramble', 'living', 'same_fb', 'foreign_fb'))
sh = {k: frac(ec[k], lambda x: x['same']) for k in ('natural', 'same_fb', 'foreign_fb')}
c5 = sh['foreign_fb'] < .05 and sh['same_fb'] >= sh['natural'] + .05 and sh['natural'] < .10
print('reinjections', reinj, '| same-lineage share', {k: round(v, 3) for k, v in sh.items()}, '| checks cut', c2, 'payloads', c3, 'dose', c4, 'lineage', c5)
ok &= c2 and c3 and c4 and c5
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
