"""Exploratory audit 2 (not registered), after channel_audit.py: is the lower death rate of agents that do NOT carry the tail a spillover, a density effect, or leftover introns?
Same re-runs as channel_audit.py (sealed harness imported unchanged; hashes checked).  Every living agent is classed by its genome at the moment of an event:
  C  carries a tail-like segment (LOOSE definition: 60, three to six digits, the arm's stop 09 or 00);
  I  no tail-like segment but some other closed intron (intron grammar as the engine parses it);
  P  neither (a 'plain' agent).
Per-action rates by class and arm; and two dose-response tables from each agent's last observed action: deaths per 1,000 actions against the share of its zone's other occupants that are C
(spillover exposure) and against zone occupancy (density)."""
import json, lzma, os, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import sel_world as S
from digit_world import parse_genome
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
ref = {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'results', 'introsel1.json.xz'), 'rb').read()))}
ARMS = ('silent', 'active')


@lru_cache(maxsize=None)
def has_intron(g): return any(kind == 'intron' for kind, *_ in parse_genome(g))


class Hook(list):
    def __init__(self, w, seg, c, old):
        super().__init__(old); self.w = w; self.c = c; self.re = re.compile('60[0-9]{3,6}' + seg[-2:]); self.last = {}; self.cache = {}
    def cls(self, g):
        r = self.cache.get(g)
        if r is None:
            r = 'C' if self.re.search(g) else ('I' if has_intron(g) else 'P'); self.cache[g] = r
        return r
    def append(self, e):
        super().append(e); k = e['event']; c = self.c; w = self.w
        if k == 'execute':
            a = w.agents.get(e['agent'])
            if a is None: return
            k0 = self.cls(a.genome); c['exec_' + k0] += 1
            occ = w.occupants(a.zone); others = [o for o in occ if o.ident != a.ident]
            share = sum(self.cls(o.genome) == 'C' for o in others) / len(others) if others else 0.0
            sb = 0 if share == 0 else (1 if share <= .25 else (2 if share <= .5 else 3))
            n = len(occ); db = 0 if n <= 5 else (1 if n <= 10 else (2 if n <= 20 else 3))
            self.last[a.ident] = (k0, sb, db)
            c['exp_exec_%s_%d' % (k0, sb)] += 1; c['den_exec_%s_%d' % (k0, db)] += 1
        elif k == 'death':
            k0 = self.cls(e['genome']); c['death_%s' % k0] += 1; c['death_%s_%s' % (k0, e['cause'])] += 1
            lk = self.last.get(e['agent'])
            if lk: c['exp_death_%s_%d' % (lk[0], lk[1])] += 1; c['den_death_%s_%d' % (lk[0], lk[2])] += 1
        elif k == 'birth' and e['parent'] is not None:
            c['birth_' + self.cls(e['genome'])] += 1


def one(args):
    seed, arm = args; seg = S.SEGMENTS[arm]
    w = S.create_world(seed)
    for a in w.agents.values(): a.genome = a.genome + seg; a.history = [(a.genome, 0)]
    c = Counter(); w.log = Hook(w, seg, c, w.log); w.advance(until_time=240.)
    return seed, arm, S.digest(list(w.log)) == ref[seed]['arms'][arm]['event_sha256'], dict(c), Counter(w.log.cls(a.genome) for a in w.agents.values())


if __name__ == '__main__':
    seeds = sorted(ref)[:N]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, [(s, a) for s in seeds for a in ARMS], chunksize=3))
    print('re-run event hashes equal stored:', sum(r[2] for r in res), 'of', len(res))
    out = {}
    for arm in ARMS:
        c = Counter(); liv = Counter()
        for seed, a, ok, cc, lv in res:
            if a == arm: c.update(cc); liv.update(lv)
        out[arm] = {'counts': dict(c), 'living_at_240': dict(liv)}
        print('\n==', arm, '| mean living at 240 by class: ' + ', '.join('%s %.1f' % (k, liv[k] / N) for k in 'CIP'))
        for k0 in 'CIP':
            e = max(1, c['exec_' + k0]); print('  class %s: actions %8d | deaths/1000 %.2f | births/1000 %.2f | by cause/1000: ' % (k0, e, 1000 * c['death_' + k0] / e, 1000 * c['birth_' + k0] / e) +
                  ', '.join('%s %.2f' % (z, 1000 * c['death_%s_%s' % (k0, z)] / e) for z in ('failed_prophecy', 'meltdown', 'starvation', 'senescence')))
        print('  exposure-response (deaths per 1,000 actions by share of zone neighbours that are C: none / <=25% / <=50% / >50%; actions in brackets)')
        for k0 in 'CIP':
            print('   %s: ' % k0 + ' | '.join('%.1f [%d]' % (1000 * c['exp_death_%s_%d' % (k0, b)] / max(1, c['exp_exec_%s_%d' % (k0, b)]), c['exp_exec_%s_%d' % (k0, b)]) for b in range(4)))
        print('  density-response (deaths per 1,000 actions by zone occupancy: <=5 / 6-10 / 11-20 / >20)')
        for k0 in 'CIP':
            print('   %s: ' % k0 + ' | '.join('%.1f [%d]' % (1000 * c['den_death_%s_%d' % (k0, b)] / max(1, c['den_exec_%s_%d' % (k0, b)]), c['den_exec_%s_%d' % (k0, b)]) for b in range(4)))
    json.dump(out, open(os.path.join(HERE, 'channel_audit2_summary.json'), 'w'), indent=1, sort_keys=True)
