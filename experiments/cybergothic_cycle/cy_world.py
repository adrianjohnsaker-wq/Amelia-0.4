"""BASE-2 harness (development draft): the cycle of the dead.  BASE-1's ecology (INTRON-SEL-1 bare, via bm_world) with one intervention on WHERE and WHEN the dead return.
The cycle read from the engine (interpretation): death (corpse) -> dwell in the Plex, anonymous and mutated (the formless) -> spliced into a host chosen at random over the Time-Circuit zones (dispersal) -> the host's code (actualisation).
Arms (same seed and founders):
  natural   the engine as it is
  homed     the payload may go only to a living Time-Circuit host of the dead agent's own lineage (return of the same); otherwise the corpse waits, as the engine's own waiting rule
  pooled    the payload always goes to one host, the lowest ident among Time-Circuit hosts (no dispersal)
  wide      the host is drawn uniformly from every living agent in every zone (a wider plane)
  fast      the dwell is cut to 5% of the engine's (the corpse returns almost at once)
  slow      the dwell is made four times the engine's
  heatnone  the heat's energy is not returned: a host that melts down no longer sends 35% of its energy to the vault (BASE-1's no-salvage arm)
  heatwide  the heat's energy is dispersed at once: the 35% a melting host gives up is shared equally among all other living agents in every zone, with no vault and no Plex pool
Energy tracking (all arms): at each time, the energy held by living hosts and their heat, the vault and the Plex pool; over the run, the energy salvaged from meltdowns, released from the vault into the pool, dispersed, and the reconstitutions (energy pulled into a new host from the archive).
Outcomes as BASE-1, plus the dispersal of the returns: reinjections, distinct host agents, distinct host lineages, and zones touched, per 100 reinjections; and the median dwell (units from corpse to its splice)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_basemat'))
import bm_world as B
import sel_world as S
from collections import Counter
import statistics
ARMS = ('natural', 'homed', 'pooled', 'wide', 'fast', 'slow', 'heatnone', 'heatwide')
TIMES = B.TIMES


def build(seed, arm):
    w = B.build(seed, 'natural')
    if arm in ('fast', 'slow'):
        f = 0.05 if arm == 'fast' else 4.0
        orig = w.enqueue
        def enqueue(when, kind, ident, token=0):
            if kind == 'ferment': when = w.now + (when - w.now) * f
            return orig(when, kind, ident, token)
        w.enqueue = enqueue
    if arm == 'heatnone': w.salvage_feedback = False
    if arm == 'heatwide':
        w.salvage_feedback = False
        okill2 = w.kill
        def kill2(agent, cause):
            if cause == 'meltdown' and agent.ident in w.agents:
                others = [a for a in w.agents.values() if a.ident != agent.ident]
                amount = max(0.0, agent.energy) * .35
                if others and amount > 0:
                    agent.energy -= amount
                    share = amount / len(others)
                    for a in others: a.energy += share
                    w.emit("heat_dispersal", agent=agent.ident, zone=agent.zone, energy=round(amount, 9), recipients=len(others))
            return okill2(agent, cause)
        w.kill = kill2
    if arm in ('homed', 'pooled', 'wide'):
        lin = {}
        okill = w.kill
        def kill(agent, cause):
            lin[agent.ident] = agent.lineage
            return okill(agent, cause)
        w.kill = kill
        ofer = w.ferment
        recycle = frozenset({1, 2, 4, 5, 7, 8}) if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical' else frozenset(range(1, 7))
        def ferment(ident):
            c = w.corpses.get(ident)
            if c is None or c.zone != 0: return ofer(ident)
            # the corpse is in the Plex and not yet mutated: the engine would mutate it, then choose a host; here we mutate identically and choose by the arm
            if not c.fermented:
                before = c.genome
                pos = w.rng.randrange(len(before)); digit = (int(before[pos]) + 1 + w.rng.randrange(9)) % 10
                c.genome = before[:pos] + str(digit) + before[pos + 1:]; c.fermented = True
                w.emit("necrotic_mutation", corpse=ident, position=pos, before=before, after=c.genome)
            hosts = [a for a in w.agents.values() if a.zone in recycle]
            if arm == 'wide': hosts = list(w.agents.values())
            if arm == 'homed': hosts = [a for a in hosts if a.lineage == lin.get(c.origin)]
            if arm == 'pooled': hosts = [min(hosts, key=lambda a: a.ident)] if hosts else []
            if not hosts:
                w.emit("recycle_waiting", corpse=ident, reason="no_time_circuit_host"); w.waiting_corpses.add(ident); return
            target = w.rng.choice(hosts)
            payload = c.genome[:min(4, len(c.genome))]; old = target.genome
            target.genome = (old[:target.ip] + payload + old[target.ip:])[:w.cfg.max_genome]
            if target.genome == old:
                w.emit("recycle_waiting", corpse=ident, reason="splice_no_change"); w.waiting_corpses.add(ident); return
            del w.corpses[ident]; w.waiting_corpses.discard(ident)
            w.emit("reinject", corpse=ident, host=target.ident, zone=target.zone, payload=payload, host_ip=target.ip, host_before=old, host_after=target.genome)
        w.ferment = ferment
    return w


def run_arm(seed, arm):
    w = build(seed, arm); out = {}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        lab = [a.lineage for a in w.agents.values()]
        out[str(int(t))] = {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'genomes': len({a.genome for a in w.agents.values()}),
                            'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0), 'reinjected': w.count['reinject'],
                            'energy': sum(a.energy for a in w.agents.values()), 'heat': sum(a.heat for a in w.agents.values()), 'vault': w.ampy_vault, 'pool': w.resources[0]}
    rein = [e for e in w.log if e['event'] == 'reinject']; born = {e['corpse']: e['time'] for e in w.log if e['event'] == 'corpse'}
    lin = {e['agent']: e['lineage'] for e in w.log if e['event'] == 'birth' and 'lineage' in e}
    n = len(rein)
    out['disp'] = {'reinjections': n, 'hosts_per100': 100 * len({e['host'] for e in rein}) / n if n else 0.0, 'zones_per100': 100 * len({e['zone'] for e in rein}) / n if n else 0.0,
                   'median_dwell': statistics.median([e['time'] - born[e['corpse']] for e in rein if e['corpse'] in born]) if n else 0.0}
    sal = sum(e['energy_to_vault'] for e in w.log if e['event'] == 'ampy_salvage'); rel = sum(e['energy_to_cthell'] for e in w.log if e['event'] == 'ampy_release')
    dis = sum(e['energy'] for e in w.log if e['event'] == 'heat_dispersal')
    out['flow'] = {'salvaged': sal, 'released': rel, 'dispersed': dis, 'reconstituted': w.count['reconstitute'], 'meltdown_deaths': sum(1 for e in w.log if e['event'] == 'death' and e['cause'] == 'meltdown')}
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
