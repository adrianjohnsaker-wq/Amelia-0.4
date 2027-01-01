"""GEO-1 gate (once per topology, CG_TOPOLOGY set before the call).  On eight fixed seeds (220090001 to 220090008):
 (1) noshock reproduces INTRON-SEL-1's bare arm exactly (event-log hash at 240 units): the module's own ferment changes nothing;
 (2) every arm has the same snapshot at t=60 (shared history before the first shock);
 (3) kills: A and B arms kill round(0.5 x living at 60) at t=60; the C arms kill exactly 3 in eligible worlds and none otherwise; noshock kills none; B arms kill round(0.5 x living at 150) at the second shock;
     the victims of plex, warp and circuit all sit in that stratum (zones read from the death events);
 (4) cut arms (shock1_cut, cut): no reinjection and no necrotic mutation after t=60;
 (5) payloads: outside 60 <= t < 150 every arm returns the corpse's own digits; in the window natural and held return the corpse's own; random differs from the own digits in at least 70% of returns;
     every shockdead payload is the opening of a shock-1 corpse genome and every shocksurv payload the opening of a shock-1 survivor genome;
 (6) held: no shock-1 corpse is returned before t=145 and at least one is returned after it;
 (7) dose: summed over the eight seeds, window reinjections of random, shockdead, shocksurv and held lie between 0.70 and 1.30 times natural's;
 (8) in eligible worlds all thirteen arms are pairwise distinct (event-log hash); population never exceeds 180; a repeat run of one seed is identical."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo_world as G, sel_world as S
ok = True; win = {a: 0 for a in G.ARMS_B}; rnd = []; held_pre = held_post = 0; sd_ok = sv_ok = True; outside_ok = True; cut_ok = True; viol_zone = True
for seed in range(220090001, 220090009):
    r = G.run_seed(seed)['arms']
    w = G.build(seed, 'noshock'); w.advance(until_time=240.)
    c1 = S.digest(w.log) == S.run_arm(seed, 'bare')['event_sha256']
    c2 = len({json.dumps(r[a]['60'], sort_keys=True) for a in G.ARMS}) == 1
    n60 = r['noshock']['60']['living']; elig = r['noshock']['eligible']
    c3 = (r['noshock']['killed1'] == 0 and all(r[a]['killed1'] == round(0.5 * n60) for a in G.ARMS_A + G.ARMS_B)
          and all(r[a]['killed1'] == (3 if elig else 0) for a in G.ARMS_C) and all(r[a]['killed2'] == round(0.5 * r[a]['150']['living']) for a in G.ARMS_B))
    c8 = all(r[a][t]['living'] <= 180 for a in G.ARMS for t in ('60', '61', '120', '180', '240')) and (not elig or len({r[a]['event_sha256'] for a in G.ARMS}) == len(G.ARMS))
    for a in ('plex', 'warp', 'circuit'):
        if not elig: continue
        w = G.run_world(seed, a)[1]
        zs = [e['zone'] for e in w.log if e['event'] == 'death' and e['cause'] == 'shock' and e['time'] <= 61]
        viol_zone &= len(zs) == 3 and all(z in G.STRATA[a] for z in zs)
    for a in G.ARMS_A + G.ARMS_B:
        w = G.run_world(seed, a)[1]
        if a in ('shock1_cut', 'cut'):
            cut_ok &= all(x['t'] < 60 for x in w.ec) and all(e['time'] < 61 for e in w.log if e['event'] == 'necrotic_mutation')
        inside = [x for x in w.ec if 60 <= x['t'] < 150]; outside = [x for x in w.ec if not 60 <= x['t'] < 150]
        outside_ok &= all(x['payload'] == x['own'] for x in outside)
        if a in ('natural', 'held'): outside_ok &= all(x['payload'] == x['own'] for x in inside)
        if a == 'natural': win[a] += len(inside)
        if a in ('random', 'shockdead', 'shocksurv', 'held'): win[a] += len(inside)
        if a == 'random': rnd += [x['payload'] != x['own'] for x in inside]
        if a == 'shockdead': sd_ok &= all(any(g.startswith(x['payload']) for g in w.pool_dead) for x in inside)
        if a == 'shocksurv': sv_ok &= all(any(g.startswith(x['payload']) for g in w.pool_surv) for x in inside)
        if a == 'held':
            held_pre += sum(1 for x in w.ec if x['cause'] == 'shock' and x['t'] < 145); held_post += sum(1 for x in w.ec if x['cause'] == 'shock' and x['t'] >= 145)
    print(seed, 'hash=SEL-1 bare', c1, '| shared t=60', c2, '| kills', c3, '| arms distinct, capped', c8); ok &= c1 and c2 and c3 and c8
c5 = outside_ok and (sum(rnd) / max(1, len(rnd))) >= .7 and sd_ok and sv_ok
c7 = all(.70 < win[a] / win["natural"] < 1.30 for a in ('random', 'shockdead', 'shocksurv', 'held'))
rep = json.dumps(G.run_seed(220090001), sort_keys=True) == json.dumps(G.run_seed(220090001), sort_keys=True)
print('window reinjections', win, '| held before 145:', held_pre, 'after:', held_post, '| random differs', round(sum(rnd) / max(1, len(rnd)), 3))
print('checks: victims in stratum', viol_zone, '| cut arms', cut_ok, '| payloads', c5, '| held', held_pre == 0 and held_post > 0, '| dose', c7, '| repeat identical', rep)
ok &= viol_zone and cut_ok and c5 and held_pre == 0 and held_post > 0 and c7 and rep
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
