"""Exploratory audit (not registered): through which route does a silent tail raise the population in INTRON-SEL-1?  Re-runs the first N seeds of the sealed
cohort (203000001 ...) in the silent, active and bare arms with the sealed harness (imported unchanged), checks every re-run event-log hash against the stored one, and reads
the logs to 240 units for three candidate routes:
  (a) running less: the share of actions that are silent no-ops (digit_nop) and the dangerous operations executed per 1,000 actions;
  (b) a place for insertions to land: the share of infection and vector insertions whose payload digits are silent once inserted, and the share landing in a closed intron's body;
  (c) a silent fraction of every living genome at 60, 120 and 240 units (digits the interpreter reads as no-ops)."""
import json, lzma, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import sel_world as S
from digit_world import decode, parse_genome
N = int(sys.argv[1])
ref = {r['seed']: r for r in json.loads(lzma.decompress(open(os.path.join(HERE, '..', 'results', 'introsel1.json.xz'), 'rb').read()))}
DANGEROUS = {'overclock', 'shrapnel', 'catastrophe'}
ARMS = ('silent', 'active', 'bare')


def silent_fraction(genomes):
    tot = sil = 0
    for g in genomes:
        sp = parse_genome(g)
        for kind, start, body, stop, end, header in sp:
            if kind == 'intron': sil += end - start
        tot += len(g)
    return sil, tot


def one(args):
    seed, arm = args
    w = S.create_world(seed)
    for a in w.agents.values():
        a.genome = a.genome + S.SEGMENTS[arm]; a.history = [(a.genome, 0)]
    snaps = {}
    for t in (60., 120., 240.):
        w.advance(until_time=t)
        snaps[int(t)] = silent_fraction([a.genome for a in w.agents.values()])
    ok = S.digest(w.log) == ref[seed]['arms'][arm]['event_sha256']
    nop_actions = {e['action'] for e in w.log if e['event'] == 'digit_nop'}
    c = Counter()
    for e in w.log:
        k = e['event']
        if k == 'execute':
            c['actions'] += 1
            if e['action'] in nop_actions: c['silent_actions'] += 1
            elif e['opcode'] in DANGEROUS: c['dangerous_run'] += 1
        elif k in ('infection', 'vector_infection'):
            before = e['before']; ip = e['target_ip'] if k == 'infection' else e['ip']; code = e['payload'] if k == 'infection' else e['code']
            c['insertions'] += 1; c['inserted_digits'] += len(code)
            after = e['after']; z = e['zone']
            s = sum(decode(after, j, z, 'self')['nop'] for j in range(ip, min(ip + len(code), len(after))))
            c['inserted_digits_silent'] += s
            c['insertions_all_silent'] += s == len(code)
            if any(kind == 'intron' and body <= ip <= stop for kind, start, body, stop, end, header in parse_genome(before)): c['into_intron_body'] += 1
            if k == 'infection': c['direct_insertions'] += 1
            else: c['vector_insertions'] += 1
    return seed, arm, ok, dict(c), snaps


if __name__ == '__main__':
    seeds = sorted(ref)[:N]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, [(s, a) for s in seeds for a in ARMS], chunksize=3))
    print('re-run event hashes equal stored:', sum(r[2] for r in res), 'of', len(res))
    out = {}
    for arm in ARMS:
        c = Counter(); sf = {60: [0, 0], 120: [0, 0], 240: [0, 0]}
        for seed, a, ok, cc, sn in res:
            if a != arm: continue
            c.update(cc)
            for t in sf: sf[t][0] += sn[t][0]; sf[t][1] += sn[t][1]
        out[arm] = dict(c); out[arm]['silent_genome_fraction'] = {t: sf[t][0] / sf[t][1] for t in sf}
        A = c['actions']
        print(arm, 'actions', A, '| silent actions %.1f%%' % (100 * c['silent_actions'] / A), '| dangerous operations run per 1,000 actions %.1f' % (1000 * c['dangerous_run'] / A),
              '| insertions', c['insertions'], '| inserted digits silent %.1f%%' % (100 * c['inserted_digits_silent'] / c['inserted_digits']),
              '| insertions wholly silent %.1f%%' % (100 * c['insertions_all_silent'] / c['insertions']), '| into an intron body %.1f%%' % (100 * c['into_intron_body'] / c['insertions']),
              '| silent share of living genomes at 60/120/240: ' + '/'.join('%.1f%%' % (100 * sf[t][0] / sf[t][1]) for t in sf))
    json.dump(out, open(os.path.join(HERE, 'buffer_audit_summary.json'), 'w'), indent=1, sort_keys=True)
