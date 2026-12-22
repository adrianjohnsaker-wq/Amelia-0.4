import os, sys, json, lzma, random, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, '/home/claude/adrianjohnsaker-wq/amelia-0.4/experiments/cybergothic_intronpop2')
import pop2_world as M
ARMS = ('keep', 'off', 'cull', 'offcull', 'off0'); T = 120.; LATER = (180., 240., 360.)
def one(seed):
    out = {}
    for arm in ARMS:
        ws = {t: M.build(seed, t + '_N') for t in ('silent', 'active')}
        for w in ws.values():
            if arm == 'off0': w.parser_mode = 'intron_active'
            w.advance(until_time=T)
        rec = {'at_T': {t: len(w.agents) for t, w in ws.items()}}
        if arm in ('cull', 'offcull'):
            n = min(len(w.agents) for w in ws.values()); rng = random.Random(seed * 31 + 5)
            for w in ws.values():
                for i in rng.sample(sorted(w.agents), len(w.agents) - n): w.kill(w.agents[i], 'cull')
        if arm in ('off', 'offcull'):
            for w in ws.values(): w.parser_mode = 'intron_active'
        for t in LATER:
            for w in ws.values(): w.advance(until_time=t)
            rec[str(int(t))] = {k: len(w.agents) for k, w in ws.items()}
        out[arm] = rec
    return out
if __name__ == '__main__':
    t0 = time.time(); mode = os.environ.get('CG_TOPOLOGY', 'hybrid')
    with ProcessPoolExecutor(2) as ex: rows = list(ex.map(one, range(215099901, 215099941)))
    lzma.open(f'/home/claude/loop_probe/{mode}.json.xz', 'wt').write(json.dumps(rows))
    n = len(rows); rng = random.Random(1); idx = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]
    print(mode, n, 'seeds', round(time.time() - t0), 's   (silent / active living hosts; ratio; 95% interval of the difference)')
    for arm in ARMS:
        line = f'  {arm:8s}'
        for key in ('at_T', '180', '240', '360'):
            s = [r[arm][key]['silent'] for r in rows]; a = [r[arm][key]['active'] for r in rows]
            d = sorted(sum(s[i] - a[i] for i in ix) / n for ix in idx)
            line += f' | t={key}: {sum(s)/n:5.1f}/{sum(a)/n:5.1f} r={sum(s)/sum(a):4.2f} [{d[100]:5.1f},{d[3899]:5.1f}]'
        print(line)
