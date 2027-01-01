"""GEO-1 parts A and C (development draft): does a shock leave a scar, and does depth matter?
Part A (scar): one shock at t=60 killing half of the living, chosen at random, with natural return (arm shock), with return switched off at t=60 (shock_cut), and the unshocked reference (noshock).
Persistence is read at the late times 300, 360 and 420 (well after the return has rebuilt the population), against the equivalence margins used elsewhere (+-5 living hosts, +-0.15 nats of founder-lineage entropy).
Part C (depth): one shock at t=60 of each stratum, each with a dose-matched location control.  The dose is the SAME KILL COUNT in every stratum (GEO_KILL, default 3 agents); only worlds in which every stratum holds at least that many agents at t=60 are eligible, so all strata are compared in the same worlds.  Strata by Numogram digit: plex {0,9}, warp {3,6}, circuit {1,2,4,5,7,8}.  The arm kills that many agents from the stratum;
its control (r_plex, r_warp, r_circuit) kills the same number drawn uniformly from ALL living agents.  The depth effect is the stratum arm minus its control: same dose, different place.
Natural return throughout (the engine's rules), identical founders and pre-shock history in every arm; the choice of victims uses a separate generator seeded from the seed.
Outcomes at 60 (pre), 61 (post), 120, 180, 240, 300, 360, 420, 480, 540, 600: living, lineages, founder-lineage entropy, births, meltdowns, corpses held, distinct genomes, mean genome length, living per zone."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'cybergothic_basemat'))
import bm_world as B
import sel_world as S
from collections import Counter
STRATA = {'plex': (0, 9), 'warp': (3, 6), 'circuit': (1, 2, 4, 5, 7, 8)}
ARMS_A = ('noshock', 'shock', 'shock_cut')
ARMS_C = ('plex', 'warp', 'circuit', 'r_plex', 'r_warp', 'r_circuit')
ARMS = ARMS_A + ARMS_C
TIMES = (120., 180., 240., 300., 360., 420., 480., 540., 600.)
T1 = 60.
FRAC = float(os.environ.get('GEO_FRAC', '0.5'))
KILL = int(os.environ.get('GEO_KILL', '3'))


def snap(w):
    deaths = Counter(e['cause'] for e in w.log if e['event'] == 'death')
    ag = list(w.agents.values()); lab = [a.lineage for a in ag]; z = Counter(a.zone for a in ag)
    return {'living': len(ag), 'lineages': len(set(lab)), 'entropy': B.entropy(lab), 'births': w.count['birth'], 'meltdowns': deaths.get('meltdown', 0),
            'corpses': len(w.corpses), 'genomes': len({a.genome for a in ag}), 'mean_len': (sum(len(a.genome) for a in ag) / len(ag)) if ag else 0.0,
            'zones': [z.get(i, 0) for i in range(10)]}


def run_arm(seed, arm):
    w = S.create_world(seed); out = {}; rg = random.Random(seed * 104729 + 7)
    w.advance(until_time=T1); out['60'] = snap(w)
    ids = sorted(w.agents); victims = []
    if arm in ('shock', 'shock_cut'): victims = rg.sample(ids, round(FRAC * len(ids)))
    elif arm in STRATA or arm.startswith('r_'):
        name = arm[2:] if arm.startswith('r_') else arm
        sizes = {n: sum(1 for i in ids if w.agents[i].zone in z) for n, z in STRATA.items()}
        out['class_size'] = sizes[name]; out['eligible'] = all(v >= KILL for v in sizes.values())
        if out['eligible']:
            cls = [i for i in ids if w.agents[i].zone in STRATA[name]]
            victims = rg.sample(cls, KILL) if arm == name else rg.sample(ids, KILL)
    for i in sorted(victims): w.kill(w.agents[i], 'shock')
    if arm == 'shock_cut': w.cfg.recycling = False
    out['killed'] = len(victims)
    out['61'] = snap(w)
    for t in TIMES:
        w.advance(until_time=t); out[str(int(t))] = snap(w)
    out['event_sha256'] = S.digest(w.log)
    return out


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
