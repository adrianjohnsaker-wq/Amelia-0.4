"""INTRON-SEL-1 harness: population-scale test of silent code.  The viral-stop engine's create_world (imported unchanged) with one intervention at time 0:
each founder's genome receives a 7-digit segment at its end (so that no later 09 of the founder's own can close the ruptured segment, and offspring, which inherit a genome's second half, inherit the segment).  Arms (same seed, same founders, same random stream; only the genomes differ):
  silent    the segment 60 b 09 (a closed intron; body b = '111', digit sum 3, so the segment sums to 18 and every founder's signature is unchanged)
  active    the segment 60 b 00 (the stop ruptured, signature unchanged): the same digits, run
  bare      no segment (reference, not a comparison for the claims)
  silent2, active2   the same with body '750' (digit sum 12, segments sum to 27 / 18: signatures unchanged), a second body
No random number is drawn by the intervention.  Outcomes are read at 60, 120, 180 and 240 model-time units."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech', 'engine'))
from collections import Counter
from digit_world import parse_genome
from legacy_engine import signature
from pilot_stop_screen import create_world
from reactor import digest

SEGMENTS = {'silent': '6011109', 'active': '6011100', 'bare': '', 'silent2': '6075009', 'active2': '6075000'}
ARMS = tuple(SEGMENTS)
TIMES = (60., 120., 180., 240.)


def carries_closed_intron(g):
    return any(kind == 'intron' for kind, *_ in parse_genome(g))


def run_arm(seed, arm):
    w = create_world(seed)
    for a in w.agents.values():
        new = a.genome + SEGMENTS[arm]
        assert signature(new) == signature(a.genome)
        a.genome = new; a.history = [(new, 0)]
    out = {}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        out[str(int(t))] = {'living': len(w.agents), 'carriers': sum(carries_closed_intron(a.genome) for a in w.agents.values()),
                            'births': w.count['birth'], 'lineages': len({a.lineage for a in w.agents.values()}),
                            'founder_descendants_alive': sum(1 for a in w.agents.values() if a.lineage <= 36),
                            'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0), 'actions': w.actions}
    out['event_sha256'] = digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {arm: run_arm(seed, arm) for arm in arms}}
