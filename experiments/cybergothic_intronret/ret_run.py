"""INTRON-RET-1 runner: the retention half of INTRON-CHANCE-1 (frozen R5 population experiment: digit_study.make_root, unchanged, and the engine in
../cybergothic_intronmech/engine) at a longer horizon and on five times the populations.  Two parser modes forked from one state: `self` (the engine's
grammar: introns silent) and `literal` (the interpreter ignores the grammar and reads the same genomes as ordinary code, the population-level chance baseline).
Read at 60, 120, 180 and 240 time units after the fork: living hosts, hosts carrying at least one closed intron, intron spans, births.  The uniform-substitution
null of INTRON-CHANCE-1 (claim A) is not repeated.  regress_ret.py checks that the 120-unit reading reproduces INTRON-CHANCE-1's sealed event-log hashes."""
import argparse, copy, hashlib, json, lzma, os, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech', 'engine'))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronchance'))
import digit_study as D
from reactor import digest

MODES = ('self', 'literal')
TIMES = (60., 120., 180., 240.)


def run_seed(seed):
    root = D.make_root(seed); common = digest(root.snapshot()); t0 = root.now
    out = {'seed': seed, 'initial_hosts': len(root.agents),
           'initial_hosts_with_intron': sum(D.span_counts(a.genome)['intron'] > 0 for a in root.agents.values()), 'modes': {}}
    for mode in MODES:
        w = copy.deepcopy(root); assert digest(w.snapshot()) == common
        w.parser_mode = mode; rec = {}
        for t in TIMES:
            w.advance(until_time=t0 + t)
            genomes = [a.genome for a in w.agents.values()]
            rec[str(int(t))] = {'living': len(genomes), 'hosts_with_intron': sum(D.span_counts(g)['intron'] > 0 for g in genomes),
                                'intron_spans': sum(D.span_counts(g)['intron'] for g in genomes), 'births': sum(1 for e in w.log if e['event'] == 'birth'),
                                'event_sha256': digest(w.log)}
        out['modes'][mode] = rec
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--first-seed', type=int, required=True); p.add_argument('--seeds', type=int, required=True)
    p.add_argument('--workers', type=int, default=4); p.add_argument('--output', required=True)
    a = p.parse_args()
    with ProcessPoolExecutor(a.workers) as ex:
        rows = []
        for i, r in enumerate(ex.map(run_seed, range(a.first_seed, a.first_seed + a.seeds), chunksize=2), 1):
            rows.append(r)
            if i % 50 == 0: print(i, '/', a.seeds, flush=True)
    rows.sort(key=lambda r: r['seed'])
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f: f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())
