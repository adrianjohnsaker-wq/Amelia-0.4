import os, sys, copy, math, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
from solar_world import *
import graph_control as GC

OPS = LE.OPS
def lz78(seq):
    """Number of phrases in an LZ78 parsing."""
    d, w, c = {}, (), 0
    for x in seq:
        w2 = w + (x,)
        if w2 in d:
            w = w2
        else:
            d[w2] = 1; c += 1; w = ()
    return c + (1 if w else 0)

def lz_norm(seq, k=10):
    n = len(seq)
    return lz78(seq) * math.log(max(n, 2), k) / n if n > 1 else 0.

def graph_for(arm, seed):
    if arm == 'canonical':
        return None
    closed, _ = GC.closed_graph(seed)
    if arm == 'closed':
        edges = closed
    else:
        edges, _ = GC.open_graph(closed, seed)
    return GC.as_adjacency(edges)

def make(S, g, seed, arm, max_agents=180, record=True):
    cfg = Config(seed=seed, actions=2_000_000, max_agents=max_agents)
    return SolarWorld(cfg, Entropy('seeded', seed), S=S, g=g, graph=graph_for(arm, seed), record=record)

def divergence(a, b):
    ga = {x.genome for x in a.agents.values()}; gb = {x.genome for x in b.agents.values()}
    if not ga and not gb: return 0.
    return 1 - len(ga & gb) / len(ga | gb)

def measure(S, g, seed, arm, T=300., t0=100., twin=False, max_agents=180):
    w = make(S, g, seed, arm, max_agents)
    pops, ts = [], []
    t = 0.
    snap = None
    while t < T:
        t += 10.
        w.advance(t)
        pops.append(len(w.agents)); ts.append(t)
        if twin and abs(t - t0) < 1e-9 and w.agents:
            snap = copy.deepcopy(w)
        if not w.agents: break
    out = dict(S=S, g=g, seed=seed, arm=arm, alive=len(w.agents), ext=not w.agents,
               ext_time=w.now if not w.agents else None, peak=w.high_water,
               melt=w.cnt['meltdown'], deaths=w.cnt['death'], births=w.cnt['birth'], fissions=w.cnt['fission'],
               intake=w.intake_total, heat_gen=w.heat_gen, acts=w.actions, opmut=w.cnt['opcode_mutation'],
               infect=w.cnt['infection'], pops=pops)
    # novelty
    toks = w.tokens
    win = 50.
    lzw = []
    for k in range(int(T // win)):
        s = [OPS.index(o) for (tt, o) in toks if k * win <= tt < (k + 1) * win]
        lzw.append(lz_norm(s) if len(s) > 200 else None)
    out['lz_windows'] = lzw
    late = [OPS.index(o) for (tt, o) in toks if tt >= t0]
    out['lz_late'] = lz_norm(late) if len(late) > 200 else None
    out['lz_late_phrases'] = lz78(late) if late else 0
    seen = {}
    for (tt, ident, gen) in w.births:
        seen.setdefault(gen, tt)
    living = {x.genome for x in w.agents.values()}
    out['genomes_total'] = len(seen)
    out['genomes_new_late'] = sum(1 for gen, tt in seen.items() if tt >= t0)
    out['genomes_new_late_persisting'] = sum(1 for gen, tt in seen.items() if tt >= t0 and gen in living)
    out['genomes_living'] = len(living)
    out['n_tokens'] = len(toks)
    if twin and snap is not None:
        b = snap
        # perturb one agent's genome digit
        a0 = b.agents[min(b.agents)]
        pos = 0
        a0.genome = a0.genome[:pos] + str((int(a0.genome[pos]) + 1) % 10) + a0.genome[pos + 1:]
        a = copy.deepcopy(snap); 
        # a = unperturbed copy of snapshot, b = perturbed
        a = None
    return out, (snap if twin else None), w

def twin_divergence(S, g, seed, arm, t0=100., span=60., max_agents=180):
    w = make(S, g, seed, arm, max_agents, record=False)
    w.advance(t0)
    if not w.agents:
        return None
    a = copy.deepcopy(w); b = copy.deepcopy(w)
    ag = b.agents[min(b.agents)]
    ag.genome = str((int(ag.genome[0]) + 1) % 10) + ag.genome[1:]
    ds = []
    t = t0
    while t < t0 + span:
        t += 5.
        a.advance(t); b.advance(t)
        ds.append(divergence(a, b))
        if not a.agents and not b.agents: break
    return ds
