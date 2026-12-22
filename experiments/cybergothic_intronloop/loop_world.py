"""INTRON-LOOP-1 harness: once a silent lineage has started a population difference, does the population carry it by positive feedback?
Founders: the INTRON-SEL-1 founders, all with the closed tail (silent history) or all ruptured (active history); natural rules to the switch time T.
At T, two manipulations, crossed as listed in ARMS:
  code   'keep' leaves the interpreter as it is; 'off' sets parser_mode='intron_active' for every host, so no closed intron is silent from then on (no genome is edited).
  size   the fraction f of living hosts left in the world.  The others are removed at random with NO TRACE (no corpse, no archive entry, no death event), by a
         generator seeded from the world seed; their forecasts go with them.  Only the number of hosts changes; resources and the rest of the state are as they were.
No switch consumes the world's own random generator.  With code='keep' and f=1 the world is event-for-event the SEL-1 world (cap on hosts raised to 5000)."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical':
    sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech_r7', 'engine'))
    import topology, legacy_engine, digit_world, reactor, pilot_stop_screen  # noqa: F401
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronsel'))
import sel_world as S
from sel_world import create_world, digest, signature

CAP = 5000
HISTORIES = ('silent', 'active')
ARMS = {'keep_full': ('keep', 1.0), 'keep_half': ('keep', 0.5), 'off_full': ('off', 1.0), 'off_half': ('off', 0.5), 'off_quarter': ('off', 0.25), 'off_match': ('off', 'match')}


def build(seed, history):
    w = create_world(seed)
    w.cfg.max_agents = CAP
    for a in w.agents.values():
        g = a.genome + S.SEGMENTS[history]; assert signature(g) == signature(a.genome); a.genome = g; a.history = [(g, 0)]
    return w


def remove_without_trace(w, ids):
    ids = set(ids)
    for i in ids:
        del w.agents[i]; w.warp_dwell.pop(i, None); w.flight_gates.pop(i, None); w.minds.pop(i, None)
    for k in [k for k, f in w.forecasts.items() if f.agent in ids]:
        del w.forecasts[k]


def switch(w, seed, arm, target=None):
    """target: number of hosts to leave (used by 'match'); otherwise taken from the arm's fraction."""
    code, f = ARMS[arm]
    live = sorted(w.agents)
    if f == 'match': keep = min(target, len(live))
    elif f < 1.0: keep = max(1, int(len(live) * f + 0.5)) if live else 0
    else: keep = len(live)
    if keep < len(live):
        remove_without_trace(w, random.Random(seed * 104729 + 11).sample(live, len(live) - keep))
    if code == 'off': w.parser_mode = 'intron_active'


def run_pair(seed, arm, T, times):
    """Both histories of one seed under one arm.  The event-log hash is taken at T+120 (at 240 units for T=120, comparable with INTRON-POP-1)."""
    worlds = {h: build(seed, h) for h in HISTORIES}
    for w in worlds.values(): w.advance(until_time=T)
    before = {h: len(w.agents) for h, w in worlds.items()}
    out = {}
    for h, w in worlds.items():
        rec = {'before': before[h]}
        switch(w, seed, arm, target=min(before.values()))
        rec['after'] = len(w.agents)
        for t in times:
            w.advance(until_time=t); rec[str(int(t))] = len(w.agents)
            if t == T + 120: rec['event_sha256'] = digest(w.log)
        rec['high_water'] = w.high_water; rec['cap_refusals'] = w.count['population_cap']
        out[h] = rec
    return out


def run_seed(seed, extra=False):
    """T=120 read at 240 for every seed; with extra, also read at 360, and the whole set again with the switch at T=60 (read at 180 and 300).  Descriptive."""
    plan = [(120, (240., 360.) if extra else (240.,))]
    if extra: plan.append((60, (180., 300.)))
    return {'seed': seed, 'switch': {str(T): {a: run_pair(seed, a, float(T), times) for a in ARMS} for T, times in plan}}
