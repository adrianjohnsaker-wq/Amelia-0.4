"""LOOP-1 runner.  One job = (arm, S0, kind, LAM, seed).  kinds: native (RHO = 0), expend (pays RHO, no return), loop (pays RHO, capture rises with surplus; also runs its
cost-matched replay), where replay = the same world re-run with the capture schedule the loop realised for that seed, exogenous, and the same investment cost paid.
g = 0.15, cap 1,500, horizon 300, RHO = 0.05."""
import json, lzma, os, sys, argparse
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_world import *
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import confirm as C

RHO, T_END, DT, CAP = 0.05, 300., 5., 1500
WARP = (3, 6)


def one_world(arm, S0, seed, rho, lam, schedule=None, record_schedule=False):
    w = LoopWorld(Config(seed=seed, actions=5_000_000, max_agents=CAP), Entropy('seeded', seed), S=S0, g=C.G_NATIVE,
                  RHO=rho, LAM=lam, schedule=schedule, graph=C.graph_for(arm, seed), record=False)
    pops, sched = [], [[S0] for _ in range(10)]
    t_ext = None
    for k in range(1, int(T_END) + 1):
        w.advance(float(k))
        if record_schedule:
            for z in range(10): sched[z].append(w.Sz[z])
        if k % int(DT) == 0:
            pops.append(len(w.agents))
        if not w.agents:
            t_ext = k
            if record_schedule:
                for z in range(10): sched[z] += [w.Sz[z]] * (int(T_END) - k)
            pops += [0] * (int(T_END / DT) - len(pops))
            break
    M = [max(0.0, x - S0) for x in w.Sz]
    tot = sum(M)
    row = dict(arm=arm, S0=S0, seed=seed, RHO=rho, LAM=lam, survived=bool(w.agents), alive=len(w.agents), births=w.cnt['birth'] - 36, deaths=w.cnt['death'],
               melt=w.cnt['meltdown'], invested=round(w.invested, 3), peak=max(pops), pops=pops, Sz_final=[round(x, 4) for x in w.Sz],
               warp_share=(sum(M[z] for z in WARP) / tot) if tot >= 0.05 else None, extinct_at=t_ext)
    return row, sched


def run_job(arm, S0, kind, lam, seed):
    if kind == 'native':
        r, _ = one_world(arm, S0, seed, 0.0, 0.0); r['kind'] = 'native'; return [r]
    if kind == 'expend':
        r, _ = one_world(arm, S0, seed, RHO, 0.0); r['kind'] = 'expend'; return [r]
    r, sched = one_world(arm, S0, seed, RHO, lam, record_schedule=True); r['kind'] = 'loop'
    q, _ = one_world(arm, S0, seed, RHO, lam, schedule=sched); q['kind'] = 'replay'
    return [r, q]


def _job(a): return run_job(*a)


GRID_S0 = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6)
ARMS = ('canonical', 'open')
LAMS = (0.01, 0.1)


def make_jobs(first, n):
    out = []
    for arm in ARMS:
        for S0 in GRID_S0:
            for seed in range(first, first + n):
                out.append((arm, S0, 'native', 0.0, seed)); out.append((arm, S0, 'expend', 0.0, seed))
                for lam in LAMS: out.append((arm, S0, 'loop', lam, seed))
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--output', required=True); p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    jobs = make_jobs(a.first_seed, a.seeds)
    with ProcessPoolExecutor(a.workers) as ex:
        rows = [r for rr in ex.map(_job, jobs, chunksize=4) for r in rr]
    open(a.output, 'wb').write(lzma.compress((json.dumps(rows, sort_keys=True, separators=(',', ':')) + '\n').encode(), preset=6))
    print('rows', len(rows))
