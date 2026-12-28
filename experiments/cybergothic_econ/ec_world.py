"""ECON-RET harness (development draft): two linked questions about the return of the dead.
(A) Do the restricted economy (a host that withholds code: silent tails) and the general economy (a population that takes its dead back) interact?  A 2 x 2 factorial in INTRON-SEL-1's tail ecology: founder tail silent or active, return of the dead intact or cut.
(B) Is the returned code a residue or just noise?  BASE-1's bare ecology; every return arm keeps the engine's own splice count, timing, necrotic mutation and host rule, except where the arm says otherwise, so the DOSE of returns is matched and only what is spliced, or where, differs.
Arms of (A), same seed and founders (the tail digits are the INTRON-SEL-1 segments):
  sil_on, sil_cut   silent tail 60 111 09, return intact / cut (cfg.recycling False)
  act_on, act_cut   active tail 60 111 00, return intact / cut
Arms of (B) (bare ecology, no tail):
  natural     the engine's rules (reproduces INTRON-SEL-1 bare exactly)
  cut         the return off
  random      the payload is four uniform random digits (noise; same host, same timing, same splice count)
  scramble    the payload is the corpse's own first four digits (after the necrotic mutation) in random order (the dead's digit composition, not its sequence)
  living      the payload is the first four digits of a random living agent's genome (code that survived, not the dead's)
  same_fb     the host is drawn from living Time-Circuit hosts of the dead agent's own lineage when there are any, else from all of them (return of the same at the engine's dose)
  foreign_fb  the host is drawn from hosts of a different lineage when there are any, else from all of them (return into others at the engine's dose)
The natural arm runs through this module's own ferment (a line-for-line copy of the engine's with extra bookkeeping); the gate requires it to reproduce INTRON-SEL-1's bare arm exactly.  Noise draws use a separate generator seeded from the seed, so the engine's random stream is shared with natural until the payloads bite.
Outcomes at 60/120/180/240 units: living, lineages, founder-lineage entropy, births, meltdowns, failed forecasts, reinjections, corpses held; per run: reinjections and the share spliced into a host of the dead agent's own lineage."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_basemat'))
import bm_world as B
import sel_world as S
from collections import Counter
ARMS_A = ('sil_on', 'sil_cut', 'act_on', 'act_cut')
ARMS_B = ('natural', 'cut', 'random', 'scramble', 'living', 'same_fb', 'foreign_fb')
ARMS = ARMS_A + ARMS_B
TIMES = B.TIMES
RECYCLE = frozenset({1, 2, 4, 5, 7, 8}) if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical' else frozenset(range(1, 7))


def build(seed, arm):
    w = S.create_world(seed)
    if arm in ARMS_A:
        seg = S.SEGMENTS['silent' if arm.startswith('sil') else 'active']
        for a in w.agents.values():
            new = a.genome + seg; a.genome = new; a.history = [(new, 0)]
        if arm.endswith('cut'): w.cfg.recycling = False
        return w
    if arm == 'cut': w.cfg.recycling = False; return w
    w.ec = []
    lin = {}; okill = w.kill
    def kill(agent, cause):
        lin[agent.ident] = agent.lineage
        return okill(agent, cause)
    w.kill = kill
    nrg = random.Random(seed * 7919 + 13)
    def ferment(ident):
        c = w.corpses.get(ident)
        if c is None or not w.cfg.recycling: return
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
        dead_lin = lin.get(c.origin)
        if arm == 'same_fb':
            pref = [a for a in hosts if a.lineage == dead_lin]; pool = pref or hosts
        elif arm == 'foreign_fb':
            pref = [a for a in hosts if a.lineage != dead_lin]; pool = pref or hosts
        else: pool = hosts
        target = w.rng.choice(pool)
        own = c.genome[:min(4, len(c.genome))]
        if arm == 'random': payload = ''.join(str(nrg.randrange(10)) for _ in own)
        elif arm == 'scramble': d = list(own); nrg.shuffle(d); payload = ''.join(d)
        elif arm == 'living':
            donor = nrg.choice(sorted(w.agents.values(), key=lambda a: a.ident)); payload = donor.genome[:len(own)] if len(donor.genome) >= len(own) else own
        else: payload = own
        old = target.genome
        target.genome = (old[:target.ip] + payload + old[target.ip:])[:w.cfg.max_genome]
        if target.genome == old:
            w.emit("recycle_waiting", corpse=ident, reason="splice_no_change"); w.waiting_corpses.add(ident); return
        del w.corpses[ident]; w.waiting_corpses.discard(ident)
        w.emit("reinject", corpse=ident, host=target.ident, zone=target.zone, payload=payload, host_ip=target.ip, host_before=old, host_after=target.genome)
        w.ec.append({'own': own, 'payload': payload, 'same': target.lineage == dead_lin})
    w.ferment = ferment
    return w


def run_arm(seed, arm):
    w = build(seed, arm); out = {}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        lab = [a.lineage for a in w.agents.values()]
        out[str(int(t))] = {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0),
                            'failed_prophecy': deaths.get('failed_prophecy', 0), 'reinjected': w.count['reinject'], 'corpses': len(w.corpses)}
    ec = getattr(w, 'ec', None)
    out['ret'] = {'reinjections': w.count['reinject'], 'same_share': (sum(x['same'] for x in ec) / len(ec)) if ec else None}
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
