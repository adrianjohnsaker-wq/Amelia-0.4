"""GEO-1 harness: geotraumatics in the digit ecology.  Does the Plex remember a shock (B), does a shock leave a scar (A), does depth matter (C)?
Every arm is INTRON-SEL-1's bare ecology (BASE-1's) struck by one or two shocks; a shock kills living agents and leaves their corpses to the engine's own return (ferment), except where an arm says otherwise.
The module's ferment is a line-for-line copy of the engine's with the payload and timing hooks below.  Victims are drawn from a separate generator seeded from the seed (seed * 104729 + 7); noise and pool draws from another (seed * 7919 + 13).
Arms (all share seed, founders and history to t=60; the first shock is at t=60, a second at t=150 in the B arms; the kill fraction is 0.5 of the living in A and B, and exactly 3 agents in C):
 reference  noshock     no shock, natural return, read to 600
 A (scar)   shock1      one shock at 60, natural return, read to 600
            shock1_cut  one shock at 60, return switched off just after it (cfg.recycling False), read to 600
 B (memory) natural     two shocks (60, 150), natural return, read to 240
            cut         two shocks, return switched off at 60
            random      two shocks; for returns made at 60 <= t < 150 the payload is four uniform random digits (same host, timing, splice count)
            shockdead   two shocks; in that window the payload is the first four digits of a randomly chosen shock-1 corpse (the shock's own dead)
            shocksurv   two shocks; in that window the payload is the first four digits of a randomly chosen survivor of shock 1
            held        two shocks; shock-1 corpses are held in the Plex and released at t=145, natural return otherwise
 C (depth)  plex, warp, circuit  one shock at 60 of exactly 3 agents drawn from the stratum (plex zones 0 and 9; warp 3 and 6; circuit 1, 2, 4, 5, 7, 8)
            rand3                  the same dose (3 agents) drawn uniformly from all living agents: the location control shared by the three strata
            A world is eligible for C if every stratum holds at least 3 agents at t=60 (recorded in every arm; ineligible worlds shock no one in the C arms).
Records: snapshots (living, lineages, founder-lineage entropy, births, meltdowns, failed forecasts, reinjected, corpses) at 60 (before the shock), 61 (after), then 120, 180, 240, 300, 360, 420, 480, 540, 600 for the 600-arms;
B arms: 120, 150 (before shock 2), 151 (after), 180, 240."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_basemat'))
import bm_world as B
import sel_world as S
from collections import Counter
STRATA = {'plex': (0, 9), 'warp': (3, 6), 'circuit': (1, 2, 4, 5, 7, 8)}
ARMS_REF = ('noshock',)
ARMS_A = ('shock1', 'shock1_cut')
ARMS_B = ('natural', 'cut', 'random', 'shockdead', 'shocksurv', 'held')
ARMS_C = ('plex', 'warp', 'circuit', 'rand3')
ARMS = ARMS_REF + ARMS_A + ARMS_B + ARMS_C
T1, T2, HOLD, FRAC, KILL = 60., 150., 145., 0.5, 3
TIMES_LONG = (120., 180., 240., 300., 360., 420., 480., 540., 600.)
RECYCLE = frozenset({1, 2, 4, 5, 7, 8}) if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical' else frozenset(range(1, 7))


def build(seed, arm):
    w = S.create_world(seed)
    w.pool_dead = []; w.pool_surv = []; w.ec = []
    nrg = random.Random(seed * 7919 + 13)
    def ferment(ident):
        c = w.corpses.get(ident)
        if c is None or not w.cfg.recycling: return
        if arm == 'held' and c.cause == 'shock' and T1 <= w.now < HOLD:
            w.enqueue(HOLD + 0.01, "ferment", ident); return
        if c.zone != 0:
            w.emit("ferment", corpse=ident, previous_zone=c.zone, zone=0); c.zone = 0; w.enqueue(w.now + 1.5, "ferment", ident); return
        if not c.fermented:
            before = c.genome
            pos = w.rng.randrange(len(before)); digit = (int(before[pos]) + 1 + w.rng.randrange(9)) % 10
            c.genome = before[:pos] + str(digit) + before[pos + 1:]; c.fermented = True
            w.emit("necrotic_mutation", corpse=ident, position=pos, before=before, after=c.genome)
        hosts = [a for a in w.agents.values() if a.zone in RECYCLE]
        if not hosts:
            w.emit("recycle_waiting", corpse=ident, reason="no_time_circuit_host"); w.waiting_corpses.add(ident); return
        target = w.rng.choice(hosts)
        own = c.genome[:min(4, len(c.genome))]
        payload = own
        if T1 <= w.now < T2:
            if arm == 'random': payload = ''.join(str(nrg.randrange(10)) for _ in own)
            elif arm == 'shockdead' and w.pool_dead:
                g = nrg.choice(w.pool_dead); payload = g[:len(own)] if len(g) >= len(own) else own
            elif arm == 'shocksurv' and w.pool_surv:
                g = nrg.choice(w.pool_surv); payload = g[:len(own)] if len(g) >= len(own) else own
        old = target.genome
        target.genome = (old[:target.ip] + payload + old[target.ip:])[:w.cfg.max_genome]
        if target.genome == old:
            w.emit("recycle_waiting", corpse=ident, reason="splice_no_change"); w.waiting_corpses.add(ident); return
        del w.corpses[ident]; w.waiting_corpses.discard(ident)
        w.emit("reinject", corpse=ident, host=target.ident, zone=target.zone, payload=payload, host_ip=target.ip, host_before=old, host_after=target.genome)
        w.ec.append({'t': w.now, 'own': own, 'payload': payload, 'cause': c.cause, 'corpse': ident})
    w.ferment = ferment
    return w


def snap(w):
    deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
    lab = [a.lineage for a in w.agents.values()]
    return {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0),
            'failed_prophecy': deaths.get('failed_prophecy', 0), 'reinjected': w.count['reinject'], 'corpses': len(w.corpses)}


def strike(w, victims):
    for i in sorted(victims): w.kill(w.agents[i], 'shock')


def run_world(seed, arm, stop=None):
    """Run one arm; return (record, world).  stop: an earlier final time, for the gate's inspections."""
    w = build(seed, arm); out = {}; rg = random.Random(seed * 104729 + 7)
    w.advance(until_time=T1); out['60'] = snap(w)
    ids = sorted(w.agents)
    sizes = {n: sum(1 for i in ids if w.agents[i].zone in z) for n, z in STRATA.items()}
    out['strata'] = sizes; out['eligible'] = all(v >= KILL for v in sizes.values())
    victims = []
    if arm in ARMS_A or arm in ARMS_B: victims = rg.sample(ids, round(FRAC * len(ids)))
    elif arm in ARMS_C and out['eligible']:
        victims = rg.sample([i for i in ids if w.agents[i].zone in STRATA[arm]] if arm in STRATA else ids, KILL)
    strike(w, victims)
    w.pool_dead = [c.genome for c in sorted(w.corpses.values(), key=lambda c: c.ident) if c.cause == 'shock']
    w.pool_surv = [a.genome for a in sorted(w.agents.values(), key=lambda a: a.ident)]
    if arm in ('shock1_cut', 'cut'): w.cfg.recycling = False
    out['killed1'] = len(victims); out['61'] = snap(w)
    if arm in ARMS_B:
        w.advance(until_time=120.); out['120'] = snap(w)
        w.advance(until_time=T2); out['150'] = snap(w)
        ids = sorted(w.agents); v2 = rg.sample(ids, round(FRAC * len(ids))) if ids else []
        strike(w, v2); out['killed2'] = len(v2); out['151'] = snap(w)
        for t in (180., 240.): w.advance(until_time=t); out[str(int(t))] = snap(w)
    else:
        for t in TIMES_LONG: w.advance(until_time=t); out[str(int(t))] = snap(w)
    out['ret'] = {'reinjections': w.count['reinject'], 'window': sum(1 for x in w.ec if T1 <= x['t'] < T2)}
    out['event_sha256'] = S.digest(w.log)
    return out, w


def run_arm(seed, arm):
    return run_world(seed, arm)[0]


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
