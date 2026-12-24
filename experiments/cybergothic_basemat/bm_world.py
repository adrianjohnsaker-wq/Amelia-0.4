"""BASE-1 harness (development draft): is the return of the dead to the living a force?  The SEL-1 bare ecology (cybergothic_intronsel, via pop_world's topology switch; no tail) with one intervention on the engine's recycling of corpses.
Arms (same seed, founders and random stream until the intervention bites):
  natural    the engine as it is: a corpse ferments in the Plex (zone 0), takes one necrotic point mutation, and its first four digits are spliced into a random Time-Circuit host
  cut        recycling off (cfg.recycling False): corpses are kept to the cap but never fermented, mutated, spliced or scavenged: the dead stay dead
  inert      the dead return but are not mutated (the necrotic point mutation is skipped): matter without virulence
  nosalvage  the heat's matter is cut: a host that melts down no longer sends 35% of its energy to the Amphi vault (salvage_feedback off), so none is released into the Plex's resource pool
  cutboth    cut and nosalvage together
Outcomes at 60/120/180/240 units: living, distinct lineage labels, founder-lineage Shannon entropy (nats), distinct living genomes, births, meltdown and failed-forecast deaths."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronpop'))
import pop_world as P
import sel_world as S
from collections import Counter
ARMS = ('natural', 'cut', 'inert', 'nosalvage', 'cutboth')
TIMES = (60., 120., 180., 240.)


def build(seed, arm):
    w = S.create_world(seed)
    if arm in ('cut', 'cutboth'): w.cfg.recycling = False
    if arm in ('nosalvage', 'cutboth'): w.salvage_feedback = False
    if arm == 'inert':
        orig = w.ferment
        def ferment(ident):
            c = w.corpses.get(ident)
            if c is not None: c.fermented = True
            return orig(ident)
        w.ferment = ferment
    return w


def entropy(labels):
    n = len(labels); c = Counter(labels)
    return -sum(k / n * math.log(k / n) for k in c.values()) if n else 0.0


def run_arm(seed, arm):
    w = build(seed, arm); out = {}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        lab = [a.lineage for a in w.agents.values()]
        out[str(int(t))] = {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': entropy(lab), 'genomes': len({a.genome for a in w.agents.values()}),
                            'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0),
                            'reinjected': w.count['reinject'], 'salvaged': w.count['ampy_salvage'], 'corpses': len(w.corpses)}
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
