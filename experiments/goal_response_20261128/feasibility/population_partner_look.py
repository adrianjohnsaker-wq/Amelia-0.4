"""FEASIBILITY LOOK (unregistered; enters no result): can a Cybergothic population be the partner B in the GOAL-RESPONSE-2 loop?
A is the 0.4 Numogram. Each step A's zone is the cue the population receives; the population's answer is the zone where its agents harvested most in the next unit of model time;
that zone is the cue A receives. Question asked: is the answer contingent on the cue (live against uncued and against a yoked cue stream), by the pooled corrected information
used for the lineage (what A's zone adds to the partner's next zone beyond its last)? Channels: a nutrient pulse in A's zone (the environment feeds where A is), or corpse fragments
of the partner's own kind delivered into A's zone (the engine's native exchange). Needs CYBERGOTHIC_ENGINE (experiments/cybergothic/engine_r7) and the 0.4 Numogram with torch."""
import os, sys, random, collections, time
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ENG = os.environ.get('CYBERGOTHIC_ENGINE', os.path.join(REPO, 'experiments', 'cybergothic', 'engine_r7'))
sys.path.insert(0, ENG); sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, REPO)
from pilot_stop_screen import create_world            # noqa: E402
import grlib as G                                       # noqa: E402
import Numogram                                         # noqa: E402

STEPS = 24; WARM = 30.0

def modal_harvest_zone(w, i0, prev):
    c = collections.Counter()
    for e in w.log[i0:]:
        if e['event'] == 'field_harvest':
            c[e['zone']] += e['intake']
    if not c:
        return prev
    top = max(c.values())
    return min(z for z, v in c.items() if v >= top - 1e-12)

def deliver(w, y, mode, dose):
    if mode == 'nourish':
        k = w.regime[y]
        accepted = min(dose, 2.5 - w.field[y][k]); w.field[y][k] += accepted; w.external_nourishment += accepted
    elif mode == 'corpse':
        genomes = [a.genome for a in w.agents.values() if a.zone != y][:1] or ['461632']
        for _ in range(int(dose)):
            w.corpse(y, genomes[0], 0, 'import')

def episode(seed, arm, mode, dose, yoke_ys=None, kappa_a=G.KAPPA_A):
    w = create_world(seed); w.advance(until_time=WARM)
    a = Numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
    y = random.Random(seed).choice(G.TIME_CIRCUIT); prev = 0; xs, ys = [], []
    for t in range(STEPS):
        ys.append(y)
        cue_zone = {'live': y, 'uncued': None, 'yoked': (yoke_ys[t] if yoke_ys else None)}[arm]
        if cue_zone is not None:
            deliver(w, cue_zone, mode, dose)
        i0 = len(w.log); w.advance(until_time=w.now + 1.0)
        x = modal_harvest_zone(w, i0, prev); prev = x; xs.append(x)
        ctx = G.a_cue(x, kappa_a)
        y = int(a.transition(y, ctx)['to'])
    return xs, ys

def pooled(eps):
    xs, ys, zs = [], [], []
    for x, y in eps:
        for t in range(1, len(x)):
            xs.append(x[t]); ys.append(y[t]); zs.append(x[t - 1])
    return G.corrected_cmi(xs, ys, zs)

if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    for mode, dose in (('nourish', 1.0), ('nourish', 3.0), ('corpse', 8)):
        t0 = time.time()
        live = [episode(71000000 + 10 * i, 'live', mode, dose) for i in range(N)]
        unc = [episode(71000000 + 10 * i, 'uncued', mode, dose) for i in range(N)]
        yok = [episode(71000000 + 10 * i, 'yoked', mode, dose, yoke_ys=live[(i + 1) % N][1]) for i in range(N)]
        out = {}
        for name, eps in (('live', live), ('uncued', unc), ('yoked', yok)):
            g, sig = pooled(eps); out[name] = '%+.4f %s' % (g, 'ABOVE every shift' if sig else 'not above')
        share = sum(1 for x, y in live for t in range(STEPS) if x[t] == y[t]) / (N * STEPS)
        print('%-8s dose %-4s N=%d: information the cue adds to the partner: live %s | uncued %s | yoked %s | partner answers in the cued zone %.2f of steps   (%.0f s)' %
              (mode, dose, N, out['live'], out['uncued'], out['yoked'], share, time.time() - t0), flush=True)
