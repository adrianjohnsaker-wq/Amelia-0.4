"""BASE-3 gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (217090001 to 217090008):
 (1) the natural arm reproduces INTRON-SEL-1's bare arm exactly (event-log hash at 240 units);
 (2) heatnone: no salvage and no dispersal events while meltdown deaths occur; natural: salvage events, no dispersal; every dispersal arm: no salvage events, dispersal events occur;
 (3) one100 gives to exactly one recipient in every event; wide arms give to every other living agent (recipients > 5 on average); local100 recipients average less than wide100's;
 (4) realised doses, summed over the eight seeds: the doses are ordered wide50 < wide100 < wide200, with wide200 between 1.5 and 3 times wide100, wide50 between 0.35 and 0.65 times it, and one100 and local100 each between 0.6 and 1.4 times it (the share is fixed, the dose realised depends on how much energy hosts hold, so it is not exact);
 (5) all seven arms are pairwise distinct in every seed; the population never exceeds 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ds_world as D, sel_world as S
ok = True; dose = {a: 0.0 for a in D.ARMS}; rec = {a: [] for a in D.ARMS}; sal = {a: 0 for a in D.ARMS}; dis = {a: 0 for a in D.ARMS}; melt = {a: 0 for a in D.ARMS}
for seed in range(217090001, 217090009):
    r = D.run_seed(seed)['arms']
    a = r['natural']['event_sha256'] == S.run_arm(seed, 'bare')['event_sha256']
    d = len({r[k]['event_sha256'] for k in D.ARMS}) == 7 and all(r[k][t]['living'] <= 180 for k in D.ARMS for t in ('60', '120', '180', '240'))
    for arm in D.ARMS:
        w = D.build(seed, arm); w.advance(until_time=240.)
        ev = [e for e in w.log if e['event'] == 'heat_dispersal']
        dose[arm] += sum(e['energy'] for e in ev); rec[arm] += [e['recipients'] for e in ev]
        sal[arm] += w.count['ampy_salvage']; dis[arm] += len(ev); melt[arm] += sum(1 for e in w.log if e['event'] == 'death' and e['cause'] == 'meltdown')
    print(seed, 'natural = SEL-1 bare', a, '| arms distinct and capped', d); ok &= a and d
mean = lambda x: sum(x) / len(x) if x else 0.0
c2 = sal['heatnone'] == 0 and dis['heatnone'] == 0 and melt['heatnone'] > 0 and sal['natural'] > 0 and dis['natural'] == 0 and all(sal[k] == 0 and dis[k] > 0 for k in D.SHARE)
c3 = all(x == 1 for x in rec['one100']) and mean(rec['wide100']) > 5 and mean(rec['wide50']) > 5 and mean(rec['wide200']) > 5 and mean(rec['local100']) < mean(rec['wide100'])
c4 = dose['wide50'] < dose['wide100'] < dose['wide200'] and 1.5 < dose['wide200'] / dose['wide100'] < 3 and .35 < dose['wide50'] / dose['wide100'] < .65 and all(.6 < dose[k] / dose['wide100'] < 1.4 for k in ('one100', 'local100'))
print('doses', {k: round(v, 1) for k, v in dose.items()}, '| mean recipients', {k: round(mean(v), 1) for k, v in rec.items() if v})
ok &= c2 and c3 and c4
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
