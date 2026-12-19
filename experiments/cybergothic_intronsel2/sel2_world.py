"""INTRON-SEL-2 harness: separates the two routes by which a closed intron helped in INTRON-SEL-1.  Imports sel_world (INTRON-SEL-1) unchanged.
Arms (same seed, same founders, same random stream):
  silent, active                 as in INTRON-SEL-1 (tail 6011109 / 6011100)
  silent_barred, active_barred   the same genomes, with a bar on insertions: any insertion by direct infection, by a vector, or by recycling (reinject)
                                 whose point would fall inside a closed intron (after its opening 60, up to and including inside its closing 09) is made
                                 immediately before the opening 60 instead.  The target's instruction pointer is left unchanged.  No random draw is added or removed.
Point mutations, fission, scavenging and time-splicing are not barred."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronsel'))
import sel_world as S
from sel_world import create_world, digest, Counter, signature, carries_closed_intron, TIMES, SEGMENTS
from digit_world import parse_genome

ARMS = ('silent', 'silent_barred', 'active', 'active_barred')
SEG = {'silent': SEGMENTS['silent'], 'silent_barred': SEGMENTS['silent'], 'active': SEGMENTS['active'], 'active_barred': SEGMENTS['active']}


def relocated(genome, ip):
    for kind, start, body, stop, end, header in parse_genome(genome):
        if kind == 'intron' and start < ip <= stop + 1:
            return start
    return ip


def install_bar(w, counts):
    orig_infect, orig_ferment, orig_deliver = w.infect, w.ferment, w.deliver_vector

    def with_moved(agents, fn, *a):
        saved = [(ag, ag.ip) for ag in agents]
        for ag in agents:
            r = relocated(ag.genome, ag.ip)
            if r != ag.ip: counts['moved'] += 1; ag.ip = r
        try: return fn(*a)
        finally:
            for ag, ip in saved: ag.ip = ip
    def infect(attacker, target):
        saved = target.ip; r = relocated(target.genome, saved)
        if r != saved: target.ip = r; counts['relocated_infect'] += 1
        try: return orig_infect(attacker, target)
        finally: target.ip = saved
    def ferment(ident):
        ags = list(w.agents.values()); saved = [(ag, ag.ip) for ag in ags]
        for ag in ags:
            r = relocated(ag.genome, ag.ip)
            if r != ag.ip: ag.ip = r; counts['relocated_other'] += 1
        try: return orig_ferment(ident)
        finally:
            for ag, ip in saved:
                if ag.ident in w.agents: ag.ip = ip
    def deliver(ident):
        ags = list(w.agents.values()); saved = [(ag, ag.ip) for ag in ags]
        for ag in ags:
            r = relocated(ag.genome, ag.ip)
            if r != ag.ip: ag.ip = r; counts['relocated_other'] += 1
        try: return orig_deliver(ident)
        finally:
            for ag, ip in saved:
                if ag.ident in w.agents: ag.ip = ip
    w.infect, w.ferment, w.deliver_vector = infect, ferment, deliver


def run_arm(seed, arm):
    w = create_world(seed); counts = Counter()
    for a in w.agents.values():
        new = a.genome + SEG[arm]
        assert signature(new) == signature(a.genome)
        a.genome = new; a.history = [(new, 0)]
    if arm.endswith('barred'): install_bar(w, counts)
    out = {}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        out[str(int(t))] = {'living': len(w.agents), 'carriers': sum(carries_closed_intron(a.genome) for a in w.agents.values()),
                            'births': w.count['birth'], 'lineages': len({a.lineage for a in w.agents.values()}),
                            'founder_descendants_alive': sum(1 for a in w.agents.values() if a.lineage <= 36),
                            'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0), 'actions': w.actions}
    out['relocated'] = dict(counts)
    out['event_sha256'] = digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {arm: run_arm(seed, arm) for arm in arms}}
