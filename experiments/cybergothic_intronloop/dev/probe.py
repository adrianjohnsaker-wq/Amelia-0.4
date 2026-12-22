import os, sys, json, lzma, math, random, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import loop_world as L
SWITCH = {60: (120., 180.), 120: (180., 240.)}
def one(seed):
    return {f'{T}|{h}|{a}': L.run_arm(seed, h, a, float(T), SWITCH[T]) for T in SWITCH for h in L.HISTORIES for a in L.ARMS}
if __name__ == '__main__':
    n = int(sys.argv[1]); mode = os.environ.get('CG_TOPOLOGY', 'hybrid'); t0 = time.time()
    with ProcessPoolExecutor(2) as ex: rows = list(ex.map(one, range(215099901, 215099901 + n)))
    lzma.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'probe_{mode}.json.xz'), 'wt').write(json.dumps(rows))
    print(mode, n, 'seeds', round(time.time() - t0), 's')
    rng = random.Random(1); idx = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]
    def ci(fn):
        d = sorted(fn(ix) for ix in idx); return fn(range(n)), d[100], d[3899]
    for T, times in SWITCH.items():
        tot = lambda key, field, ix: sum(rows[i][key][field] for i in ix)
        end = str(int(times[-1]))
        print(f' switch at {T}, read at {end}')
        for a in L.ARMS:
            s, ac = f'{T}|silent|{a}', f'{T}|active|{a}'
            print(f'   {a:11s} after {tot(s,"after",range(n))/n:5.1f}/{tot(ac,"after",range(n))/n:5.1f}  end {tot(s,end,range(n))/n:5.1f}/{tot(ac,end,range(n))/n:5.1f}  ratio {tot(s,end,range(n))/tot(ac,end,range(n)):4.2f}'
                  f'  growth per head {(tot(s,end,range(n))+tot(ac,end,range(n)))/(tot(s,"after",range(n))+tot(ac,"after",range(n))):4.2f}')
        g = lambda a, t, ix: math.log(sum(tot(f'{T}|{h}|{a}', t, ix) for h in L.HISTORIES) / sum(tot(f'{T}|{h}|{a}', 'after', ix) for h in L.HISTORIES))
        for code, small in (('off', 'off_half'), ('off', 'off_quarter'), ('keep', 'keep_half')):
            for t in (str(int(times[0])), end):
                v, lo, hi = ci(lambda ix: g(code + '_full', t, ix) - g(small, t, ix))
                print(f'   Phi {code} full vs {small.split("_")[1]:7s} at {t}: {v:+.3f} [{lo:+.3f},{hi:+.3f}]')
