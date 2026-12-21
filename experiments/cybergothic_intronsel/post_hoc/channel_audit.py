"""Exploratory audit (not registered): which of three candidate population channels has any traction in INTRON-SEL-1?
  spillover        does the tail's effect reach agents that do not carry it? (infection from carriers into non-carriers, shrapnel at non-carriers, prophecy capture from non-carriers,
                   and the fate of non-carriers in the silent arm against the active arm)
  positive feedback  does a longer-lived carrier lineage compound? (per-capita birth and death rates by carrier status, tail inheritance at fission, tail loss)
  heat / density   zone occupancy and heat seen by carriers and non-carriers (heat is per agent in this engine; density enters through the shared zone resource pool and the clock-rate congestion term)
Re-runs the first N seeds of the sealed cohort (203000001 ...) in the silent and active arms with the sealed harness (imported unchanged); a hook on the log's append reads the live
agents at the moment of each event; every re-run event-log hash is checked against the stored one.  Two definitions of a tail carrier are used: EXACT (the genome contains the arm's 7-digit segment verbatim) and LOOSE (the genome contains a segment-like tail: 60, three to six digits, then the
arm's stop (09 in the silent arm, 00 in the active arm), so a body digit mutated or an insertion inside the body still counts).  Counts and rates are given for LOOSE; EXACT carrier numbers are given for living agents."""
import json, lzma, os, re, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import sel_world as S
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
ref = {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'results', 'introsel1.json.xz'), 'rb').read()))}
ARMS = ('silent', 'active')
SNAP = (60., 120., 180., 240.)


class Hook(list):
    def __init__(self, w, seg, c, old):
        super().__init__(old); self.w = w; self.seg = seg; self.c = c
        self.re = re.compile('60[0-9]{3,6}' + seg[-2:])
    def car(self, ident):
        a = self.w.agents.get(ident)
        return None if a is None else bool(self.re.search(a.genome))
    def append(self, e):
        super().append(e)
        k = e['event']; c = self.c; w = self.w; seg = self.seg
        if k == 'execute':
            a = w.agents.get(e['agent'])
            if a is None: return
            key = 'C' if self.re.search(a.genome) else 'N'
            c[key + '_exec'] += 1
            c[key + '_occ'] += len(w.occupants(a.zone))
            c[key + '_heat'] += e['heat']
            c[key + '_energy'] += e['energy']
        elif k == 'infection':
            at, tg = self.car(e['attacker']), self.car(e['target'])
            if at is None or tg is None: return
            before_has = bool(self.re.search(e['before'])); after_has = bool(self.re.search(e['after']))
            c['inf_%s_to_%s' % ('C' if at else 'N', 'C' if before_has else 'N')] += 1
            att = w.agents[e['attacker']].genome
            m = self.re.search(att)
            if at and m:
                p0 = e['attacker_ip']; span = set(range(m.start(), m.end()))
                if any(((p0 + j) % len(att)) in span for j in range(len(e['payload']))):
                    c['inf_payload_from_tail_to_%s' % ('C' if before_has else 'N')] += 1
            if before_has and not after_has: c['inf_breaks_tail'] += 1
        elif k == 'prophecy_success':
            owner = self.car(e['agent']); zone = e['zone']
            occ = [a for a in w.occupants(zone) if a.ident != e['agent']]
            c['ps_%s' % ('C' if owner else 'N')] += 1
            c['ps_donors_C'] += sum(bool(self.re.search(a.genome)) for a in occ); c['ps_donors_N'] += sum(not self.re.search(a.genome) for a in occ)
            c['ps_energy_%s' % ('C' if owner else 'N')] += e['energy_transferred']
        elif k == 'address_corruption':
            src, vic = self.car(e['source']), self.car(e['agent'])
            if src is None or vic is None: return
            c['shr_%s_at_%s' % ('C' if src else 'N', 'C' if vic else 'N')] += 1
        elif k == 'birth':
            if e['parent'] is None: return
            par = e['parent']; child = bool(self.re.search(e['genome']))
            pc = self.car(par)
            c['birth_%s_child_%s' % ('C' if pc else 'N', 'C' if child else 'N')] += 1
        elif k == 'death':
            has = bool(self.re.search(e['genome']))
            c['death_%s_%s' % ('C' if has else 'N', e['cause'])] += 1


def one(args):
    seed, arm = args
    seg = S.SEGMENTS[arm]
    w = S.create_world(seed)
    for a in w.agents.values():
        a.genome = a.genome + seg; a.history = [(a.genome, 0)]
    c = Counter(); w.log = Hook(w, seg, c, w.log)
    snaps = {}
    for t in SNAP:
        w.advance(until_time=t)
        loose = sum(bool(w.log.re.search(a.genome)) for a in w.agents.values()); exact = sum(seg in a.genome for a in w.agents.values())
        snaps[int(t)] = (loose, len(w.agents) - loose, exact)
    ok = S.digest(list(w.log)) == ref[seed]['arms'][arm]['event_sha256']
    return seed, arm, ok, dict(c), snaps


def rate(c, k): return c[k] / max(1, c[k.split('_')[0] + '_exec'])

if __name__ == '__main__':
    seeds = sorted(ref)[:N]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, [(s, a) for s in seeds for a in ARMS], chunksize=3))
    print('re-run event hashes equal stored:', sum(r[2] for r in res), 'of', len(res))
    out = {}
    for arm in ARMS:
        c = Counter(); sn = {int(t): [0, 0, 0] for t in SNAP}
        for seed, a, ok, cc, s in res:
            if a != arm: continue
            c.update(cc)
            for t in sn: sn[t][0] += s[t][0]; sn[t][1] += s[t][1]; sn[t][2] += s[t][2]
        out[arm] = {'counts': dict(c), 'living_by_status': sn}
        print('\n==', arm, '(%d populations)' % N)
        print(' mean living loose carriers / non-carriers (exact carriers) at 60,120,180,240:', ' | '.join('%.1f / %.1f (%.1f)' % (sn[t][0] / N, sn[t][1] / N, sn[t][2] / N) for t in sn))
        for s in 'CN':
            e = max(1, c[s + '_exec'])
            print(' actor %s: actions %d | mean zone occupancy %.2f | mean heat %.3f | mean energy %.3f' % (s, c[s + '_exec'], c[s + '_occ'] / e, c[s + '_heat'] / e, c[s + '_energy'] / e))
        print(' infections by attacker->target status (target status before):', {k: v for k, v in sorted(c.items()) if k.startswith('inf_')})
        print(' prophecy successes by owner status:', {k: v for k, v in sorted(c.items()) if k.startswith('ps_')})
        print(' shrapnel (attacker->victim):', {k: v for k, v in sorted(c.items()) if k.startswith('shr_')})
        print(' births parent->child:', {k: v for k, v in sorted(c.items()) if k.startswith('birth_')})
        for s in 'CN':
            print(' deaths of %s by cause:' % s, {k[len('death_%s_' % s):]: v for k, v in sorted(c.items()) if k.startswith('death_%s_' % s)})
    json.dump(out, open(os.path.join(HERE, 'channel_audit_summary.json'), 'w'), indent=1, sort_keys=True)
