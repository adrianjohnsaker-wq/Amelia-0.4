"""GEO-1 harness, part B (development draft): is the returned code a MEMORY of a shock, or only a perturbation?
Geotraumatics (CCRU, 'Barker Speaks') treats the lower strata as an unconscious memory bank of shocks.  In this ecology the Plex (zone 0) receives the dead and splices a
four-digit piece of each into a living Time-Circuit host.  ECON-RET found that under ordinary running the returned content does not matter (random digits equal the dead's).
Here the ecology is struck twice (a shock kills a fixed fraction of the living, chosen at random, at t=60 and t=150); only what is returned BETWEEN the shocks (t from 60 to 150) differs.
Arms (same seed, same founders, same shock times and fractions; the engine's own rules outside the window):
  noshock     natural return, no shocks (reference)
  natural     natural return, two shocks
  cut         two shocks, return switched off at t=60 just after the first shock (cfg.recycling False); identical to natural until then
  random      two shocks; within the window the payload is four uniform random digits (same host, timing and splice count)
  shockdead   two shocks; within the window the payload is the first four digits of a randomly chosen shock-1 corpse (the shock's own dead, returned at the engine's dose)
  shocksurv   two shocks; within the window the payload is the first four digits of a randomly chosen survivor of shock 1 (code that passed the shock)
  held        two shocks; natural return, but the shock-1 corpses are held in the Plex and released at t=145 (stored, then discharged just before the second shock)
The geotrauma reading predicts shockdead (and held) beat random; ECON-RET predicts no content effect.
Noise and pool draws use a separate generator seeded from the seed, so the engine's random stream is not touched by the choice."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'cybergothic_basemat'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'cybergothic_econ'))
import bm_world as B
import sel_world as S
from collections import Counter
ARMS = ('noshock', 'natural', 'cut', 'random', 'shockdead', 'shocksurv', 'held')
T1, T2, HOLD = 60., 150., 145.
FRAC = float(os.environ.get('GEO_FRAC', '0.6'))
RECYCLE = frozenset({1, 2, 4, 5, 7, 8}) if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical' else frozenset(range(1, 7))


def shock(w, rg, frac):
    ids = sorted(w.agents); k = round(frac * len(ids)); chosen = rg.sample(ids, k) if k else []
    for i in sorted(chosen): w.kill(w.agents[i], 'shock')
    return len(chosen)


def build(seed, arm):
    w = S.create_world(seed)
    w.pool_dead = []; w.pool_surv = []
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
    w.ferment = ferment
    return w


def snap(w):
    deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
    lab = [a.lineage for a in w.agents.values()]
    return {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0),
            'failed_prophecy': deaths.get('failed_prophecy', 0), 'reinjected': w.count['reinject'], 'corpses': len(w.corpses)}


def run_arm(seed, arm):
    w = build(seed, arm); out = {}; rg = random.Random(seed * 104729 + 7)
    w.advance(until_time=T1); out['pre1'] = snap(w)
    if arm != 'noshock':
        n1 = shock(w, rg, FRAC)
        w.pool_dead = [c.genome for c in w.corpses.values() if c.cause == 'shock']
        w.pool_surv = [a.genome for a in sorted(w.agents.values(), key=lambda a: a.ident)]
        out['killed1'] = n1
        if arm == 'cut': w.cfg.recycling = False
    out['post1'] = snap(w)
    w.advance(until_time=T2); out['pre2'] = snap(w)
    if arm != 'noshock': out['killed2'] = shock(w, rg, FRAC)
    out['post2'] = snap(w)
    for t in (180., 240.):
        w.advance(until_time=t); out[str(int(t))] = snap(w)
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
