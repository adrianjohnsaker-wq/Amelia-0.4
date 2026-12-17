import sys, json, time
sys.path.insert(0, '.')
import mech_world as M
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    seeds = range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2]))
    t = time.time()
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(M.run_seed, seeds))
    json.dump(rows, open(sys.argv[3], 'w'), sort_keys=True)
    el = [r for r in rows if r['eligible']]
    print(len(rows), 'seeds', len(el), 'eligible', round(time.time() - t), 's')
    for a in M.ARMS:
        print(f'{a:20}', 'survived', sum(r['arms'][a]['survived'] for r in el), 'meltdown', sum(r['arms'][a]['meltdown'] for r in el),
              'dang_exec', sum(r['arms'][a]['dangerous_executed'] for r in el), 'dang_supp', sum(r['arms'][a]['dangerous_suppressed'] for r in el))
