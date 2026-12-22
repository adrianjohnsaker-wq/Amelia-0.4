"""INTRON-POP harness: mosaic populations.  Topology from the environment (CG_TOPOLOGY = hybrid | canonical; hybrid is the viral-stop engine exactly as in INTRON-SEL-1, canonical the CAN-2/R7 engine).  The SEL-1 world (cybergothic_intronsel/sel_world, imported unchanged) with one intervention at time 0: every founder
receives the 7-digit tail, closed (60 111 09, silent) or ruptured (60 111 00, active), and the SHARE of silent founders is the factor.  The same digits, the same signatures, the same random stream;
which founders get which version is fixed by founder rank within the zone it starts in (zones hold four founders each, ranked by ident), never drawn.
  share 0, 1/4, 1/2, 3/4, 1 : the first 0, 1, 2, 3, 4 founders of each zone are silent
Because lineage labels are inherited at fission, every living agent can be traced to a silent-founder or active-founder lineage inside one population: that is what separates a protection
that stays with the lineage that holds it from one that is shared with its neighbours."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if os.environ.get('CG_TOPOLOGY', 'hybrid') == 'canonical':
    # canonical Numogram: the CAN-2/R7 engine (topology-aware, ../cybergothic_intronmech_r7/engine) is imported first; sel_world's own imports then resolve to these cached modules.
    sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech_r7', 'engine'))
    import topology, legacy_engine, digit_world, reactor, pilot_stop_screen  # noqa: F401
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronsel'))
import sel_world as S
from collections import Counter
SEG = {True: S.SEGMENTS['silent'], False: S.SEGMENTS['active']}
SHARES = (0, 1, 2, 3, 4)          # silent founders per zone (of 4)
TIMES = (60., 120., 180., 240.)


def founders_by_zone(w):
    z = {}
    for a in sorted(w.agents.values(), key=lambda a: a.ident): z.setdefault(a.zone, []).append(a.ident)
    return z


def run_share(seed, k):
    w = S.create_world(seed)
    rank = {}
    for zone, ids in founders_by_zone(w).items():
        for r, i in enumerate(ids): rank[i] = r
    silent_ids = set()
    for a in w.agents.values():
        sil = rank[a.ident] < k
        if sil: silent_ids.add(a.ident)
        new = a.genome + SEG[sil]; a.genome = new; a.history = [(new, 0)]
    out = {'founders_silent': len(silent_ids)}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        sl = sum(1 for a in w.agents.values() if a.lineage in silent_ids); al = sum(1 for a in w.agents.values() if a.lineage not in silent_ids)
        out[str(int(t))] = {'living': len(w.agents), 'silent_lineage': sl, 'active_lineage': al, 'births': w.count['birth'],
                            'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0), 'actions': w.actions}
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, shares=SHARES):
    return {'seed': seed, 'shares': {str(k): run_share(seed, k) for k in shares}}
