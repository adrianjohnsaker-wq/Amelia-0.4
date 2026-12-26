"""BASE-4 gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (218090001 to 218090008):
 (1) the natural arm reproduces INTRON-SEL-1's bare arm exactly (event-log hash at 240 units);
 (2) heatnone: no salvage and no dispersal events while meltdowns occur; natural: salvage, no dispersal; every other arm: no salvage events, dispersal events occur;
 (3) rand1, poor1, rich1 and burst_one give to exactly one recipient per event; smooth and burst_all give to more than five on average;
 (4) poor1: in every event the recipient held the least energy of the other living agents; rich1: the most;
 (5) burst arms: at most 13 delivery events per world (one per 20-unit boundary), and the mean largest event is more than twice smooth's;
 (6) the energy delivered in each arm is between 0.5 and 1.6 times smooth's (the same share; the realised total depends on who is alive to melt down);
 (7) all eight arms are pairwise distinct in every seed; the population never exceeds 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lm_world as M, sel_world as S
ok = True; tot = {a: 0.0 for a in M.ARMS}; rec = {a: [] for a in M.ARMS}; sal = {a: 0 for a in M.ARMS}; dis = {a: 0 for a in M.ARMS}; melt = {a: 0 for a in M.ARMS}; ev_n = {a: [] for a in M.ARMS}; big = {a: [] for a in M.ARMS}
pr = True; rr = True
for seed in range(218090001, 218090009):
    r = M.run_seed(seed)['arms']
    a = r['natural']['event_sha256'] == S.run_arm(seed, 'bare')['event_sha256']
    d = len({r[k]['event_sha256'] for k in M.ARMS}) == 8 and all(r[k][t]['living'] <= 180 for k in M.ARMS for t in ('60', '120', '180', '240'))
    for arm in M.ARMS:
        w = M.build(seed, arm); w.advance(until_time=240.)
        ev = [e for e in w.log if e['event'] == 'heat_dispersal']
        tot[arm] += sum(e['energy'] for e in ev); rec[arm] += [e['recipients'] for e in ev]; ev_n[arm].append(len(ev)); big[arm].append(max((e['energy'] for e in ev), default=0.0))
        sal[arm] += w.count['ampy_salvage']; dis[arm] += len(ev); melt[arm] += sum(1 for e in w.log if e['event'] == 'death' and e['cause'] == 'meltdown')
        if arm == 'poor1': pr &= all(abs(e['recipient_energy'] - e['others_min']) < 1e-9 for e in ev)
        if arm == 'rich1': rr &= all(abs(e['recipient_energy'] - e['others_max']) < 1e-9 for e in ev)
    print(seed, 'natural = SEL-1 bare', a, '| arms distinct and capped', d); ok &= a and d
mean = lambda x: sum(x) / len(x) if x else 0.0
c2 = sal['heatnone'] == 0 and dis['heatnone'] == 0 and melt['heatnone'] > 0 and sal['natural'] > 0 and dis['natural'] == 0 and all(sal[k] == 0 and dis[k] > 0 for k in M.ARMS if k not in ('natural', 'heatnone'))
c3 = all(all(x == 1 for x in rec[k]) for k in ('rand1', 'poor1', 'rich1', 'burst_one')) and mean(rec['smooth']) > 5 and mean(rec['burst_all']) > 5
c5 = all(max(ev_n[k]) <= 13 for k in ('burst_all', 'burst_one')) and all(mean(big[k]) > 2 * mean(big['smooth']) for k in ('burst_all', 'burst_one'))
c6 = all(.5 < tot[k] / tot['smooth'] < 1.6 for k in M.ARMS if k not in ('natural', 'heatnone'))
print('delivered', {k: round(v, 1) for k, v in tot.items()}, '| mean largest event', {k: round(mean(v), 1) for k, v in big.items() if v and mean(v) > 0}, '| poorest/richest recipient checks', pr, rr)
ok &= c2 and c3 and pr and rr and c5 and c6
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
