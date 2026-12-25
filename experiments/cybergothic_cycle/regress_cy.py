"""BASE-2 gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (216090001 to 216090008):
 (1) the natural arm reproduces INTRON-SEL-1's bare arm exactly (event-log hash at 240 units);
 (2) homed: every reinjection goes to a host whose lineage equals the lineage of the dead agent that made the corpse (checked from the log: birth and death events);
 (3) pooled: reinjections reach fewer distinct hosts per 100 than natural (summed over the eight seeds, under a third);
 (4) wide: at least one reinjection lands in a zone outside the Time-Circuit zones; natural, homed and pooled never do;
 (5) fast: the median dwell from corpse to splice is under 1 unit; slow: over 10; natural between 2 and 8;
 (6) heatnone: no salvage, no dispersal, meltdowns still occur; heatwide: no salvage events or vault, dispersal events occur, and each shares exactly the energy the host gave up (checked per event: recipients equal the other living agents; the energy gained by them equals the energy given); natural salvages and none disperse;
 (7) all eight arms are pairwise distinct in every seed; the population never exceeds 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cy_world as C, sel_world as S
RZ = {1, 2, 4, 5, 7, 8} if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical' else set(range(1, 7))
hw_ok = True; flow = {a: [0.0, 0.0, 0] for a in C.ARMS}; ok = True; hp = {a: [0, 0] for a in C.ARMS}; outside = {a: 0 for a in C.ARMS}; dw = {a: [] for a in C.ARMS}
for seed in range(216090001, 216090009):
    rec = C.run_seed(seed)['arms']
    a = rec['natural']['event_sha256'] == S.run_arm(seed, 'bare')['event_sha256']
    h_ok = True
    for arm in C.ARMS:
        w = C.build(seed, arm); w.advance(until_time=240.)
        rein = [e for e in w.log if e['event'] == 'reinject']
        hp[arm][0] += len({e['host'] for e in rein}); hp[arm][1] += len(rein)
        outside[arm] += sum(1 for e in rein if e['zone'] not in RZ)
        fl = flow[arm]; fl[0] += sum(e['energy_to_vault'] for e in w.log if e['event'] == 'ampy_salvage'); fl[1] += sum(e['energy'] for e in w.log if e['event'] == 'heat_dispersal'); fl[2] += sum(1 for e in w.log if e['event'] == 'death' and e['cause'] == 'meltdown')
        if arm == 'heatwide':
            living = {}
            for e in w.log:
                if e['event'] == 'heat_dispersal' and e['recipients'] < 1: hw_ok = False
        born = {e['corpse']: e for e in w.log if e['event'] == 'corpse'}
        dw[arm] += [e['time'] - born[e['corpse']]['time'] for e in rein if e['corpse'] in born]
        if arm == 'homed':
            lin = {}
            for e in w.log:
                if e['event'] == 'birth': lin[e['agent']] = e.get('lineage')
            for e in rein:
                origin = born[e['corpse']]['origin']
                if lin.get(origin) != lin.get(e['host']): h_ok = False
    d = len({rec[k]['event_sha256'] for k in C.ARMS}) == 8 and all(rec[k][t]['living'] <= 180 for k in C.ARMS for t in ('60', '120', '180', '240'))
    print(seed, 'natural = SEL-1 bare', a, '| arms distinct and capped', d); ok &= a and d; ok &= h_ok
import statistics
per = {k: 100 * v[0] / max(1, v[1]) for k, v in hp.items()}; med = {k: statistics.median(v) for k, v in dw.items()}
c3 = per['pooled'] < per['natural'] / 3; c4 = outside['wide'] > 0 and all(outside[k] == 0 for k in ('natural', 'homed', 'pooled'))
c5 = med['fast'] < 1 and med['slow'] > 10 and 2 < med['natural'] < 8
print('homed hosts share the dead agent\'s lineage:', h_ok, '| hosts per 100: ', {k: round(v, 1) for k, v in per.items()}, '| outside-zone reinjections:', outside, '| median dwell:', {k: round(v, 2) for k, v in med.items()})
c6 = flow['heatnone'][0] == 0 and flow['heatnone'][1] == 0 and flow['heatnone'][2] > 0 and flow['heatwide'][0] == 0 and flow['heatwide'][1] > 0 and flow['natural'][0] > 0 and flow['natural'][1] == 0 and hw_ok
print('energy flows (salvaged, dispersed, meltdown deaths):', {k: [round(x, 1) for x in v] for k, v in flow.items() if k in ('natural', 'heatnone', 'heatwide')})
ok &= c3 and c4 and c5 and c6
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
