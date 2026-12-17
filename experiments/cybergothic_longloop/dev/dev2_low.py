import sys, json, lzma
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from concurrent.futures import ProcessPoolExecutor
from loop1_run import run_job
SEEDS = range(186399901, 186399925)
def job(a): return run_job(*a)
if __name__ == '__main__':
    jobs = [(arm, S0, kind, lam, s) for arm in ('canonical', 'open') for S0 in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5) for kind, lam in (('loop', 0.03), ('loop', 0.1), ('expend', 0.0)) for s in SEEDS]
    with ProcessPoolExecutor(4) as ex: rows = [r for rr in ex.map(job, jobs, chunksize=4) for r in rr]
    open('dev/dev2_low.json.xz', 'wb').write(lzma.compress(json.dumps(rows).encode()))
    import collections
    G = collections.defaultdict(list)
    for r in rows: G[(r['arm'], r['kind'], r['LAM'], r['S0'])].append(r)
    for k, v in sorted(G.items()): print(k, 'surv %.2f' % (sum(e['survived'] for e in v) / len(v)), 'births %.0f' % (sum(e['births'] for e in v) / len(v)), 'warp', [round(e['warp_share'], 2) for e in v if e['warp_share'] is not None][:3])
