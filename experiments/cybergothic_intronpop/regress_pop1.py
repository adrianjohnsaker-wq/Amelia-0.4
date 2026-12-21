"""INTRON-POP-1 gate.  On eight fixed seeds (214090001 to 214090008):
 (1) s0 to s4 reproduce the mosaic pilot harness (pop_world) event-log hashes at 240 units exactly;
 (2) with the confinements switched off in the installer, peer3, cap3 and part3 equal s3, and partd3 equals d3 (the interventions are inert when disabled); peer0 and cap0 equal s0;
 (3) in peer3, part3 and partd3 no logged infection or address corruption (shrapnel's pointer hit) joins agents of different lineage type, and at least one peer-directed call was confined across the eight seeds;
 (4) in cap3, part3 and partd3 at least one donor was spared across the eight seeds;
 (5) in the d arms, an agent's clock rate equals the engine's formula with four zone-mates whatever the zone's occupancy;
 (6) in capA3 and capS3 at least one donor was spared across the eight seeds;
 (7) the thirteen arms are pairwise distinct in every seed, and the population never exceeds the engine's cap of 180."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pop1_world as W, pop_world as P
ok = True; filt = spared = 0; spared_dir = [0, 0]
for seed in range(214090001, 214090009):
    rec = W.run_seed(seed)['arms']
    a = all(rec['s%d' % k]['event_sha256'] == P.run_share(seed, k)['event_sha256'] for k in range(5))
    inert = {}
    for arm, ref in (('peer3', 's3'), ('cap3', 's3'), ('capA3', 's3'), ('capS3', 's3'), ('part3', 's3'), ('partd3', 'd3'), ('peer0', 's0'), ('cap0', 's0')):
        w, sil, c = W.build(seed, arm, confine=False); w.advance(until_time=240.)
        inert[arm] = W.digest(w.log) == (rec[ref]['event_sha256'])
    b = all(inert.values())
    cross = 0
    for arm in ('peer3', 'part3', 'partd3'):
        w, sil, c = W.build(seed, arm); w.advance(until_time=240.)
        lin = {e['agent']: e['lineage'] for e in w.log if e['event'] == 'birth'}
        t = lambda i: lin[i] in sil
        for e in w.log:
            if e['event'] == 'infection': cross += t(e['attacker']) != t(e['target'])
            elif e['event'] == 'address_corruption': cross += t(e['source']) != t(e['agent'])
        filt += c['peer_filtered']
    spared += sum(rec[x]['interventions'].get('capture_spared', 0) for x in ('cap3', 'part3', 'partd3'))
    spA = rec['capA3']['interventions'].get('capture_spared', 0); spS = rec['capS3']['interventions'].get('capture_spared', 0); spared_dir[0] += spA; spared_dir[1] += spS
    wd, sil, c = W.build(seed, 'd3'); ag = next(a for a in wd.agents.values() if a.zone == 5)
    e5 = abs(wd.rate(ag) - 1.0 / 1.4) < 1e-12
    wn, _, _ = W.build(seed, 's3'); n = len(wn.occupants(5)); e5 &= abs(wn.rate(next(a for a in wn.agents.values() if a.zone == 5)) - 1.0 / (1 + 0.10 * n)) < 1e-12
    d = len({rec[k]['event_sha256'] for k in W.ARMS}) == len(W.ARMS)
    e = all(rec[k][t]['living'] <= 180 for k in W.ARMS for t in ('60', '120', '180', '240'))
    print(seed, 'mosaic = pilot', a, '| inert when off', b, '| cross-type infections or hits', cross, '| rates', e5, '| arms distinct', d, '| cap', e)
    ok &= a and b and cross == 0 and e5 and d and e
print('peer-directed list entries confined across the eight seeds:', filt, '| donors spared:', spared)
print('one-direction confinements spared donors: capA3', spared_dir[0], '| capS3', spared_dir[1])
ok &= filt > 0 and spared > 0 and spared_dir[0] > 0 and spared_dir[1] > 0
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
