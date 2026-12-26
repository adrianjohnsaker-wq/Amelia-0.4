"""BASE-4 harness (development draft): does the engine respond to the intensity with which the heat's energy arrives, or only to its sum?
Same ecology and the same 35% share as BASE-3 (INTRON-SEL-1 bare; salvage off in every arm but natural).  The energy a melting host gives up is routed in one of these ways; the TOTAL given up is the same share in every arm (the total realised depends on who is alive to melt down, and is reported):
  natural    the engine's vault route
  heatnone   no return
  smooth     shared at once and equally among all other living agents (BASE-3's wide100)
  rand1      all of it to one random other living agent (BASE-3's one100)
  poor1      all of it to the living agent (other than the melting host) with the LEAST energy: it flattens the differences of energy between hosts
  rich1      all of it to the living agent with the MOST energy: it steepens them
  burst_all  accumulated and delivered as one lump equally to all living agents, at the first meltdown after each 20-unit boundary (lumpy in time, smooth in space)
  burst_one  accumulated and delivered as one lump to one random living agent, at the same times (lumpy in time and in space)
Random choices use a separate generator seeded from the seed.  Outcomes as BASE-3 plus the spread of energy across hosts (standard deviation and maximum) at each time."""
import os, sys, random, math, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_cycle'))
import cy_world as C
B, S = C.B, C.S
ARMS = ('natural', 'heatnone', 'smooth', 'rand1', 'poor1', 'rich1', 'burst_all', 'burst_one')
SHARE = .35; BURST = 20.0


def build(seed, arm):
    w = B.build(seed, 'natural')
    if arm == 'heatnone': w.salvage_feedback = False
    if arm not in ('natural', 'heatnone'):
        w.salvage_feedback = False
        rg = random.Random(seed * 6271 + 29); okill = w.kill; st = {'pending': 0.0, 'bucket': 0}
        def deliver(amount, how, note):
            living = sorted(w.agents.values(), key=lambda a: a.ident)
            if not living or amount <= 0: return
            if how == 'all': rec = living
            else: rec = [rg.choice(living)]
            for a in rec: a.energy += amount / len(rec)
            w.emit("heat_dispersal", agent=-1, zone=-1, energy=round(amount, 9), recipients=len(rec), note=note)
        def kill(agent, cause):
            if cause == 'meltdown' and agent.ident in w.agents:
                others = sorted((a for a in w.agents.values() if a.ident != agent.ident), key=lambda a: a.ident)
                amount = max(0.0, agent.energy) * SHARE if others else 0.0
                if arm.startswith('burst'):
                    bk = int(w.now // BURST)
                    if bk > st['bucket']:
                        deliver(st['pending'], 'all' if arm == 'burst_all' else 'one', 'lump'); st['pending'] = 0.0; st['bucket'] = bk
                    if amount > 0: agent.energy -= amount; st['pending'] += amount
                elif amount > 0:
                    if arm == 'smooth': rec = others
                    elif arm == 'rand1': rec = [rg.choice(others)]
                    elif arm == 'poor1': rec = [min(others, key=lambda a: (a.energy, a.ident))]
                    else: rec = [max(others, key=lambda a: (a.energy, -a.ident))]
                    emin = min(a.energy for a in others); emax = max(a.energy for a in others); renergy = rec[0].energy if len(rec) == 1 else -1.0
                    agent.energy -= amount
                    for a in rec: a.energy += amount / len(rec)
                    w.emit("heat_dispersal", agent=agent.ident, zone=agent.zone, energy=round(amount, 9), recipients=len(rec), note=arm,
                           recipient_energy=round(renergy, 6), others_min=round(emin, 6), others_max=round(emax, 6))
            return okill(agent, cause)
        w.kill = kill
    return w


def run_arm(seed, arm):
    w = build(seed, arm); out = {}
    for t in B.TIMES:
        w.advance(until_time=t)
        deaths = B.Counter(e['cause'] for e in w.log if e['event'] == 'death')
        lab = [a.lineage for a in w.agents.values()]; en = [a.energy for a in w.agents.values()]
        out[str(int(t))] = {'living': len(w.agents), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0),
                            'energy': sum(en), 'heat': sum(a.heat for a in w.agents.values()), 'energy_sd': statistics.pstdev(en) if len(en) > 1 else 0.0, 'energy_max': max(en) if en else 0.0,
                            'fissions': w.count['fission'] if 'fission' in w.count else 0}
    ev = [e for e in w.log if e['event'] == 'heat_dispersal']
    out['flow'] = {'released': sum(e['energy_to_cthell'] for e in w.log if e['event'] == 'ampy_release'), 'dispersed': sum(e['energy'] for e in ev), 'events': len(ev),
                   'largest_event': max((e['energy'] for e in ev), default=0.0), 'meltdown_deaths': sum(1 for e in w.log if e['event'] == 'death' and e['cause'] == 'meltdown')}
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
