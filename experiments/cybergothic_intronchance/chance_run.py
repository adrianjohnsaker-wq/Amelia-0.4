"""INTRON-CHANCE-1 runner.  Re-runs the frozen R5 population experiment (digit_study.make_root / measure, unchanged; engine from
../cybergothic_intronmech/engine) for the four parser modes and, from each run's event ledger after the fork, records for every
single-digit genome_mutation event whether it created a new closed intron span, and the probability that a UNIFORMLY random
single-digit substitution of that pre-mutation genome would have done so (Monte Carlo, K = 64 substitutions per event,
RNG keyed by the SHA-256 of the seed, mode and event index; the estimate adds no variance of consequence to the seed-level comparison and its
sampling variance is recorded).  regress_chance.py checks that this loop reproduces digit_study.run_seed's event-log hashes."""
import argparse, copy, hashlib, json, lzma, os, random, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech', 'engine'))
sys.path.insert(0, HERE)
import digit_study as D
from digit_world import parse_genome
from reactor import digest

MODES = D.MODES
K = 64


def spans(g):
    return {(s[1], s[4]) for s in parse_genome(g) if s[0] == 'intron'}


def uniform_probability(before, key):
    """P(a uniform single-digit substitution creates an intron span not present before), estimated with K draws."""
    old = spans(before); L = len(before)
    rng = random.Random(int.from_bytes(hashlib.sha256(key.encode()).digest(), 'big'))
    hit = 0
    for _ in range(K):
        pos = rng.randrange(L); new = (int(before[pos]) + 1 + rng.randrange(9)) % 10
        if spans(before[:pos] + str(new) + before[pos + 1:]) - old: hit += 1
    return hit / K


def run_seed(seed, follow=120.):
    root = D.make_root(seed); common = digest(root.snapshot()); start = len(root.log); n0 = len(root.agents); t0 = root.now
    initial = {a.genome for a in root.agents.values()}
    out = {'seed': seed, 'follow_time': follow, 'initial_hosts': n0,
           'initial_hosts_with_intron': sum(D.span_counts(a.genome)['intron'] > 0 for a in root.agents.values()), 'modes': {}}
    for mode in MODES:
        w = copy.deepcopy(root); assert digest(w.snapshot()) == common
        w.parser_mode = mode; w.advance(until_time=t0 + follow)
        res = D.measure(w, start, n0, initial, t0, t0 + follow, root.reactor_input, root.reactor_spent, root.external_nourishment)
        n = created = 0; expected = 0.0; var = 0.0; logq = 0.0
        for j, e in enumerate(w.log[start:]):
            if e['event'] != 'genome_mutation' or len(e['before']) != len(e['after']) or e['before'] == e['after']: continue
            n += 1; created += int(bool(D.mutation_created_introns(e)))
            p = uniform_probability(e['before'], f'{seed}:{mode}:{j}')
            expected += p; var += p * (1 - p) / K
        out['modes'][mode] = {'single_digit_mutations': n, 'created_events': created, 'expected_created_uniform': expected,
                              'expected_sampling_variance': var,
                              'mutation_created_intron_spans': res['mutation_created_intron_spans'],
                              'final_intron_spans': res['final_intron_spans'], 'final_gene_spans': res['final_gene_spans'],
                              'hosts_with_intron': res['hosts_with_intron'], 'final_living': res['final_living'],
                              'births': res['births'], 'deaths': res['deaths'], 'empty_at_horizon': res['empty_at_horizon'],
                              'agent_time': res['agent_time'], 'event_sha256': res['event_sha256']}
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
            if i % 10 == 0: print(i, '/', a.seeds, flush=True)
    rows.sort(key=lambda r: r['seed'])
    payload = (json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with open(a.output, 'wb') as f: f.write(lzma.compress(payload, preset=6))
    print('sha256', hashlib.sha256(open(a.output, 'rb').read()).hexdigest())
