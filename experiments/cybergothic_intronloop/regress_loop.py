"""INTRON-LOOP-1 gate (before and after the cohort, in each topology).
 (1) Anchor: keep_full at T=120 reproduces the committed INTRON-POP-1 s4 (silent) and s0 (active) event-log hashes at 240 units, seeds 214000001 to 214000008.
 On seeds 215099901 to 215099908:
 (2) switching the code off changes nothing before T and no 'intron' instruction is silent after it;
 (3) traceless removal leaves no death or corpse event, drops the removed hosts' forecasts, and leaves resources and field untouched;
 (4) half and quarter leave the stated number of hosts; match leaves both histories with the smaller number;
 (5) the cap of 5000 never refuses a birth; a repeated run gives the same record."""
import json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loop_world as L
mode = os.environ.get('CG_TOPOLOGY', 'hybrid')
rows = json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'cybergothic_intronpop', 'results', f'intropop1_{mode}.json.xz'), 'rb').read()))
ok = True; anchored = 0
for r in rows[:8]:
    p = L.run_pair(r['seed'], 'keep_full', 120., (240.,))
    for h, ref in (('silent', 's4'), ('active', 's0')):
        same = p[h]['event_sha256'] == r['arms'][ref]['event_sha256']; anchored += same; ok &= same
print('anchor: keep_full equals committed POP-1 hashes in', anchored, 'of 16')
silent_nops = 0
for seed in range(215099901, 215099909):
    a_ok = b_ok = c_ok = d_ok = True
    for h in L.HISTORIES:
        ref = L.build(seed, h); ref.advance(until_time=120.)
        w = L.build(seed, h); w.advance(until_time=120.); n0 = len(w.log); L.switch(w, seed, 'off_full')
        a_ok &= L.digest(w.log) == L.digest(ref.log)
        silent_nops += sum(1 for e in ref.log if e['event'] == 'digit_decode' and e['decision']['kind'] == 'intron' and e['decision']['nop'])
        w.advance(until_time=240.)
        a_ok &= not any(e['event'] == 'digit_decode' and e['decision']['kind'] == 'intron' and e['decision']['nop'] for e in w.log[n0:])
        for arm, f in (('off_half', 0.5), ('off_quarter', 0.25)):
            w = L.build(seed, h); w.advance(until_time=120.)
            n, before, res, fld, logn = len(w.agents), set(w.agents), list(w.resources), [list(x) for x in w.field], len(w.log)
            L.switch(w, seed, arm); gone = before - set(w.agents)
            b_ok &= len(w.log) == logn and w.resources == res and w.field == fld and not any(x.agent in gone for x in w.forecasts.values()) and set(w.minds) == set(w.agents)
            c_ok &= len(w.agents) == max(1, int(n * f + 0.5))
    p = L.run_pair(seed, 'off_match', 120., (240.,))
    c_ok &= p['silent']['after'] == p['active']['after'] == min(p['silent']['before'], p['active']['before'])
    q = L.run_pair(seed, 'off_match', 120., (240.,))
    d_ok = p == q and all(p[h]['cap_refusals'] == 0 and p[h]['high_water'] < L.CAP for h in L.HISTORIES)
    print(seed, 'code switch', a_ok, '| traceless', b_ok, '| sizes', c_ok, '| cap and repeat', d_ok); ok &= a_ok and b_ok and c_ok and d_ok
print('silent intron instructions before the switch:', silent_nops); ok &= silent_nops > 0
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
