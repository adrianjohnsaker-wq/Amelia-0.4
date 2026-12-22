"""INTRON-POP-1 harness: where does a silent lineage's help to an active lineage travel?  Imports pop_world (mosaic founders) and sel_world (INTRON-SEL-1) unchanged.  Topology from CG_TOPOLOGY (hybrid | canonical).
Arms (same seed, same founders, same random stream until an intervention bites):
  s0 .. s4          natural ecology; 0, 9, 18, 27, 36 of the 36 founders carry the closed tail (silent), the others the ruptured tail (active); the first k founders of each zone are silent
  peer3             s3 with peer-directed actions (infection, shrapnel, ampy corruption and the other targets chosen among the actor's zone-mates) confined to agents of the actor's own lineage type
  cap3              s3 with prophecy capture confined to donors of the owner's lineage type (the forecast's aggregate is still read over the whole zone)
  capA3, capS3      s3 with one direction of the confinement only: capA3, an active owner takes nothing from silent donors (silent owners still take from everyone); capS3, a silent owner takes nothing from active donors
  part3             s3 with both
  d0, d3            s0 and s3 with the congestion term of the clock rate held at its founding value (four zone-mates) instead of the zone's current occupancy
  partd3            s3 with both confinements and fixed congestion
Lineage type: silent if the agent's lineage label is that of a silent founder, otherwise active.  In an all-active population (shares s0, d0) a confinement has nothing to confine; peer0 and cap0 (not run in the cohort; checked in the gate) must equal s0.  No intervention draws or discards a random number itself; a confinement that changes the list a draw is made from changes the stream from that point."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronsel'))
import pop_world as P
import sel_world as S
from sel_world import Counter, digest, signature
try: import topology as T   # the CAN-2/R7 engine's zone sets (canonical runs); the viral-stop engine has none
except ImportError: T = None

ARMS = ('s0', 's1', 's2', 's3', 's4', 'peer3', 'cap3', 'capA3', 'capS3', 'part3', 'd0', 'd3', 'partd3')
SHARE = {'peer0': 0, 'cap0': 0, 's0': 0, 's1': 1, 's2': 2, 's3': 3, 's4': 4, 'peer3': 3, 'cap3': 3, 'capA3': 3, 'capS3': 3, 'part3': 3, 'd0': 0, 'd3': 3, 'partd3': 3}
PEER = {'peer0', 'peer3', 'part3', 'partd3'}; CAP = {'cap0', 'cap3', 'capA3', 'capS3', 'part3', 'partd3'}; DENS = {'d0', 'd3', 'partd3'}
FOUNDING_OCCUPANCY = 4
TIMES = P.TIMES


def install(w, silent_ids, arm, counts, confine=True):
    typ = lambda ag: ag.lineage in silent_ids
    if arm in DENS:
        furnace, slow = (T.FURNACE, T.SLOW) if T is not None else ((7, 8, 9), (0,))
        def rate(agent):
            if not w.cfg.local_clocks: return 1.0
            base = 2.8 if agent.zone in furnace else (0.8 if agent.zone in slow else 1.0)
            return min(8.0, base * (1 + 0.15 * agent.heat) / (1 + 0.10 * FOUNDING_OCCUPANCY))
        w.rate = rate
    if arm in PEER and confine:
        orig = w.occupants
        def occupants(zone, exclude=None):
            lst = orig(zone, exclude)
            if exclude is None: return lst
            me = w.agents.get(exclude)
            if me is None: return lst
            t = typ(me); out = [a for a in lst if typ(a) == t]
            counts['peer_filtered'] += len(lst) - len(out); counts['peer_calls'] += 1
            return out
        w.occupants = occupants
    if arm in CAP and confine:
        def resolve_forecasts(changed_zone):
            for ident, f in list(w.forecasts.items()):
                if f.zone != changed_zone or w.actions <= f.created_action or w.now > f.expires: continue
                owner = w.agents.get(f.agent)
                if owner is None: continue
                members = w.occupants(f.zone)
                aggregate = sum(signature(a.genome) for a in members) % 9
                if aggregate != f.target: continue
                total = 0.0; t = typ(owner)
                for donor in members:
                    if donor.ident != owner.ident:
                        spare = (typ(donor) != t) if arm not in ('capA3', 'capS3') else ((not t and typ(donor)) if arm == 'capA3' else (t and not typ(donor)))
                        if spare: counts['capture_spared'] += 1; continue
                        amount = min(max(0.0, donor.energy) * 0.30, 1.0)
                        donor.energy -= amount; total += amount
                owner.energy += total
                del w.forecasts[ident]
                w.emit("prophecy_success", prophecy=ident, agent=owner.ident, zone=f.zone, target=f.target, collective=aggregate, energy_transferred=round(total, 6))
        w.resolve_forecasts = resolve_forecasts


def build(seed, arm, confine=True):
    k = SHARE[arm]
    w = S.create_world(seed); rank = {}
    for zone, ids in P.founders_by_zone(w).items():
        for r, i in enumerate(ids): rank[i] = r
    silent_ids = set()
    for a in w.agents.values():
        sil = rank[a.ident] < k
        if sil: silent_ids.add(a.ident)
        g = a.genome + P.SEG[sil]; assert signature(g) == signature(a.genome); a.genome = g; a.history = [(g, 0)]
    counts = Counter(); install(w, silent_ids, arm, counts, confine)
    return w, silent_ids, counts


def run_arm(seed, arm):
    w, silent_ids, counts = build(seed, arm)
    out = {'founders_silent': len(silent_ids)}
    for t in TIMES:
        w.advance(until_time=t)
        deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
        sl = sum(1 for a in w.agents.values() if a.lineage in silent_ids)
        out[str(int(t))] = {'living': len(w.agents), 'silent_lineage': sl, 'active_lineage': len(w.agents) - sl, 'births': w.count['birth'],
                            'meltdowns': deaths.get('meltdown', 0), 'failed_prophecy': deaths.get('failed_prophecy', 0), 'actions': w.actions}
    out['interventions'] = dict(counts)
    out['event_sha256'] = digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {arm: run_arm(seed, arm) for arm in arms}}
