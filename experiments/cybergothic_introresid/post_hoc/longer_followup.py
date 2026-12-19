"""Exploratory audit (not registered): does the intact stop codon's advantage persist beyond the 24-unit deadline?  Re-runs the first N eligible seeds of the sealed INTRON-RESID-1
results in the N arms (no operation suppressed: INTRON-MECH-1's natural trial, intact and ruptured stop) with the sealed harness imported unchanged, checks each 24-unit event hash
against the stored one, and then lets the world run on to 48 and 96 units after the contact, reading whether the original recipient is alive at 24, 48 and 96 units."""
import copy, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import resid_world as R
T = R.T
from pilot_stop_screen import create_world
from reactor import digest
N = int(sys.argv[1])
ref = [r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'results', 'introresid1.json.xz'), 'rb').read())) if r['eligible']][:N]


def one(r):
    seed = r['seed']
    screen = create_world(seed); screen.advance(until_time=180.)
    sel = T.select_event(screen.log)
    replay = create_world(seed, R.ResidWorld); replay.pause_action = sel['action']
    try: replay.advance(until_time=180.)
    except T.PauseAction as ex: pending = ex.ident
    t0 = replay.now; out = {'seed': seed, 'agree': 0, 'arms': {}}
    for stop in ('intact', 'ruptured'):
        arm = f'{stop}_N'
        w = copy.deepcopy(replay); w.suppressed_set = R.SETS['N']
        w.intervention = {**sel, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        w.advance(until_time=t0 + 24.)
        out['agree'] += digest(w.log) == r['arms'][arm]['event_sha256']
        alive = {24: int(sel['target'] in w.agents)}
        for h in (48., 96.):
            w.advance(until_time=t0 + h); alive[int(h)] = int(sel['target'] in w.agents)
        out['arms'][stop] = alive
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, ref, chunksize=2))
    print('24-unit event hashes equal stored:', sum(r['agree'] for r in res), 'of', 2 * len(res))
    import random
    n = len(res); rng = random.Random('intron-resid-1-longer-followup-v1')
    for h in (24, 48, 96):
        i = [r['arms']['intact'][h] for r in res]; q = [r['arms']['ruptured'][h] for r in res]
        d = [a - b for a, b in zip(i, q)]; pt = 100 * sum(d) / n
        boots = sorted(100 * sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(4000))
        print(f'{h} units: intact {sum(i)}/{n}, ruptured {sum(q)}/{n}; gap {pt:+.1f} [{boots[100]:+.1f}, {boots[3899]:+.1f}]')
    json.dump(res, open(os.path.join(HERE, 'longer_followup_rows.json'), 'w'))
