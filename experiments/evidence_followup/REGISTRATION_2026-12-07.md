# CyberGothic prospective study record — 7 December 2026
This record fixes two experimental plans and their runnable wrappers before any of their new graph or fresh-seed outcomes are run. The historical comparisons and graph-only checks described in the plans were already known. This is a public GitHub record, not an RFC 3161 timestamp or proof of independent implementation. Both simulations are separate from the live tablet.
# Closed-furnace wiring control — fixed plan

Status: Fixed before outcomes. No outcomes from these new graph arms have been run or inspected.

## Question and scope

Does the previously observed relationship between rapid supply switching and
founder-clade diversity depend on canonical Numogram wiring when a random graph
also keeps the Warp {3,6} closed? The existing open-random-graph control did not
separate a changed wiring from loss of closure. The simulation is an isolated
Python ecology, not a direct run of the Android Amelia application.

The graph is structurally closed when no edge from {3,6} points outside it.
Closure here does not mean absolute confinement: the original engine's
transient line of flight and the study's source-local cargo exit remain as
implemented in every condition.

## Graphs and simulation

For each of the 64 original seed clusters 92000001–92000064, compare:

1. Canonical closed: the already recorded LIFETIME-6 canonical summary.
2. Random closed: 8,192 attempted directed degree-preserving swaps starting at
   the canonical graph, retaining its self-loops and disallowing Warp exits.
3. Random opened: graph 2 with one randomly selected legal double-edge swap that
   gives exactly one Warp exit, while retaining degrees and self-loops.

Every graph has ten labelled nodes, 29 unique directed edges, each labelled
node's original in- and out-degree, and exactly its original four self-loops.
The random choices are produced by the versioned SHA-256 seed derivations in
`graph_control.py`. This fixed-length chain defines the null ensemble. It is
not asserted to be uniform, and the canonical graph is the starting state for
every chain. Unique graphs, accepted swaps and distance from canonical are
reported; no chain is selected or replaced by its outcomes.

The two new graph conditions use the archived, source-verified LIFETIME-5
ecology, in canonical role mode. For each seed and graph, there are four supply
periods P2, P12, P48 and STABLE, each with the original two mirrored controller
assignments. Each world runs to model time 360. This yields 1,024 new worlds;
512 archived canonical worlds provide the matched comparator. The seed range
is deliberately reused from LIFETIME-6; it is not a fresh, independent
replication of those previously published data. A historical canonical seed was
replayed before drafting this plan and matched the archived engine summary on
64 checked metric/hash fields; structural graph tests used other seeds. No
new-graph outcome has been looked at.

## Outcomes and analysis

Average the two mirrors within each graph, seed and period. Write H for the
founder-clade entropy in nats at the horizon, with the exact LIFETIME-5
definition, including its treatment of extinct worlds. Define
`D = H(P2) - H(P12)`. Two co-primary, two-sided contrasts are

* `D(random closed) - D(canonical closed)`;
* `D(random open) - D(random closed)`.

Use 20,000 whole-seed paired bootstrap resamples, a deterministic RNG seed
specified in the analysis script and two-sided bootstrap tail probabilities.
Apply Holm step-down at familywise 0.05 to the two primary tests. Also report
unadjusted 95% and simultaneous Bonferroni 97.5% percentile intervals and the
individual graph/period means. A null result is inconclusive, not equivalence.
The single-edge opening changes two directed edges in order to preserve degrees;
its effect is the effect of this opening operation, not closure in isolation
from every other possible change.

Secondary, exploratory outcomes: the analogous P2−P48 and P2−STABLE entropy
contrasts; the originally registered LIFETIME-6 P2−mean(P48, STABLE) contrasts
for modelled net sink per 1,000 agent-time and mean positive reserve; fission
births, population, and graph-level descriptive measures. Record uncertainty,
missing or failed worlds and deviations; do not replace failed seeds or stop
early based on outcomes. Seeds are clusters; worlds within seed are not
independent replicates.

All claims are limited to this finite graph-generation ensemble, the specified
model and the selected historical cohort. In particular, the random closed
comparison does not imply a general proof about the Numogram or physical heat.

# Cost of silence in births — fixed plan

Status: Fixed before outcomes. No outcome seeds have been run or inspected.

In the original R6 study, intact stops were associated with fewer births than
ruptured stops. This result was selected after the data and its original
unadjusted interval was exploratory. This follow-up evaluates that direction
using 300 preassigned populations, seeds 184000001–184000300, without topping
up, replacement or dropping adverse outcomes.

The original R6 digit-genome engine is used unchanged. It is the older hybrid
zone-role ecology, not live tablet Amelia and not the later canonical-role
engine. This is an explicit scope limitation. Seeds are distinct from those in
the recovered R6 evidence. A historical seed, 43001, was replayed before this
plan and all 12 state/event hashes across its six branches matched.

## Selection and matched treatments

Run each population and apply the original `stop_trial.select_event` rule: the
first eligible natural infection entering a recognised recipient intron before
the original deadline. Selection happens before branches exist. Report the
numbers screened, selected and without a qualifying encounter. The same selected
world and random state are forked into the original six arms. The primary
comparison uses the three retained-transfer arms:

* intact: the original stop and normal self-parser;
* ruptured: stop changed from `09` to `00`;
* active: original genome retained, recipient reads its introns as active.

For each selected recipient, count births generated by the recipient and its
parent-defined descendants during the original 24 model-time-unit follow-up.
This is the engine's `long.descendant_births`. It is a lineage count and may
include births by descendants, not just by the original recipient; it is not a
per-capita birth rate, and observations end at 24 model-time units. Report all
arm totals and survival of the original recipient. Exposure-only branches,
living descendants, and any outcome beyond the specified comparison are
secondary. No claim is made that the stop edit has no other effects or that
the active interpreter changes only one intron.

## Analysis

For each selected population calculate ruptured minus intact and active minus
intact lineage births. The single joint primary hypothesis is that both mean
differences are greater than zero. With 20,000 population-cluster bootstrap
resamples, use one-sided approximate tail probabilities
`(1 + number of resampled means <= 0) / 20001`; the intersection-union p-value
is the maximum of the two component p-values. The hypothesis is supported only
if both estimates are positive and the joint p is at most 0.05. Report each
estimate, 95% percentile interval, component and joint p, selection fraction,
and arm-specific birth totals and survival counts. Selection is determined
before intervention but restricts interpretation to qualifying encounters.

The sample size matches the earlier larger screen and is not a guarantee of
power. No benefit or biological evolution is inferred from a count in this
engine. A separate canonical-mode replication remains necessary.

## Bound source and input hashes
* `graph_control.py` — SHA-256 `44977b1ce14131ad08f10294ded1d4078dc339f35266fc4c4e01da2a25db213a`
* `run_control.py` — SHA-256 `e77b561920b60712bac4716ee28ad4efeeb983ca8c6d319bcdb2b63c3fffdb73`
* `analyse_control.py` — SHA-256 `505dbfc23b10fea42e5177c5a466731383c0a81602567848ddc5e9cc3d7813fc`
* `run_birth.py` — SHA-256 `f2d0f144d48360e43578b7ebe9d2e505d1b0986eb5e6f617e1c134f618e9d3b4`
* `analyse_birth.py` — SHA-256 `3c1ef6f2f8c297840288675996ec18d2944e565fcabac52ffca002b1f94dcf5b`
* `BUNDLE.json` — SHA-256 `8533aa072c271afe744a60cab7decab3271e8f318d6d93e4f3a5e967431ed122`
* `SEEDS.json` — SHA-256 `1699e6e5f69dace859dcc28378d89b6cd13e6f2d71d28e97c1cdf05f37e3d3bd`
* `EVIDENCE_MANIFEST_SHA256.json` — SHA-256 `cc3a6b6b06b1342f5f0abb4be0d058a8f0af1c63bb4be95ed225fd4b3e4f11f5`

The original LIFETIME-6 bundle contains 69 source files with their own checksums; the R6 evidence manifest binds its associated archived implementation. The file hashes above do not replace later public distribution of those underlying files.

## Bound source: graph_control.py

```python
"""Constrained graph null for a ten-zone CyberGothic furnace control.

This module does not simulate organisms.  Its graph construction and structural
checks are deliberately separate from the archived ecological engine.
"""
from __future__ import annotations

import hashlib
import random
from collections import Counter

NODES = tuple(range(10))
WARP = frozenset((3, 6))
CANONICAL = frozenset(
    (source, target)
    for source, targets in {
        0: (0, 9), 1: (1, 2, 7, 8), 2: (3, 4, 5, 7),
        3: (3, 6), 4: (1, 5, 7), 5: (1, 4, 6),
        6: (3,), 7: (1, 2, 5, 8), 8: (1, 7, 9),
        9: (0, 1, 9),
    }.items() for target in targets
)


def degree_vector(edges):
    return (tuple(sum(a == z for a, _ in edges) for z in NODES),
            tuple(sum(b == z for _, b in edges) for z in NODES))


def escape_edges(edges):
    return frozenset((a, b) for a, b in edges if a in WARP and b not in WARP)


def validate(edges, exits):
    edges = frozenset(edges)
    assert len(edges) == len(CANONICAL) == 29
    assert all(a in NODES and b in NODES for a, b in edges)
    assert degree_vector(edges) == degree_vector(CANONICAL)
    assert {(a, b) for a, b in edges if a == b} == {
        (a, b) for a, b in CANONICAL if a == b}
    assert len(escape_edges(edges)) == exits
    return edges


def derived_seed(tag, seed):
    return int.from_bytes(hashlib.sha256(f"{tag}:{seed}".encode()).digest(), "big")


def closed_graph(seed, attempts=8192):
    """Run a fixed-length, reproducible edge-swap chain from the canonical graph.

    The resulting distribution is this particular finite chain, not a claim to
    sample uniformly from all degree-matched closed directed graphs.
    """
    rng = random.Random(derived_seed("closed-furnace-swap-v1", seed))
    edges = set(CANONICAL)
    accepted = 0
    for _ in range(attempts):
        options = sorted(e for e in edges if e[0] != e[1])
        (a, b), (c, d) = rng.sample(options, 2)
        if a == c or b == d or a == d or c == b:
            continue
        new = {(a, d), (c, b)}
        if len(new) != 2 or new & edges:
            continue
        if any(x in WARP and y not in WARP for x, y in new):
            continue
        edges.difference_update(((a, b), (c, d)))
        edges.update(new)
        accepted += 1
    result = validate(edges, 0)
    return result, {"attempts": attempts, "accepted": accepted,
                    "canonical_edges_replaced": len(CANONICAL - result)}


def open_graph(edges, seed):
    """Perform one degree-preserving swap creating exactly one Warp exit."""
    original = validate(edges, 0)
    options = []
    for a, b in sorted(original):
        if a not in WARP or b not in WARP or a == b:
            continue
        for c, d in sorted(original):
            if c in WARP or d in WARP or c == d:
                continue
            new = {(a, d), (c, b)}
            if len(new) == 2 and not new & original:
                candidate = (original - {(a, b), (c, d)}) | new
                validate(candidate, 1)
                options.append((a, b, c, d, candidate))
    if not options:
        raise ValueError("No legal one-swap opening exists for this graph")
    choice = random.Random(derived_seed("warp-opening-swap-v1", seed)).choice(options)
    return frozenset(choice[4]), {"candidate_swaps": len(options),
                                "removed": [[choice[0], choice[1]], [choice[2], choice[3]]],
                                "added": [[choice[0], choice[3]], [choice[2], choice[1]]]}


def as_adjacency(edges):
    return {a: tuple(sorted(b for x, b in edges if x == a)) for a in NODES}


def structural_audit(n=256, start=604000):
    samples = []
    for seed in range(start, start + n):
        closed, stats = closed_graph(seed)
        opened, opening = open_graph(closed, seed)
        assert len(closed - opened) == len(opened - closed) == 2
        samples.append((closed, stats, opening))
    counts = Counter(tuple(sorted(g)) for g, _, _ in samples)
    return {
        "tested_graphs": n, "distinct_closed_graphs": len(counts),
        "duplicate_draws": n-len(counts),
        "min_accepted_swaps": min(s["accepted"] for _, s, _ in samples),
        "max_accepted_swaps": max(s["accepted"] for _, s, _ in samples),
        "mean_accepted_swaps": sum(s["accepted"] for _, s, _ in samples) / n,
        "min_edges_replaced": min(s["canonical_edges_replaced"] for _, s, _ in samples),
        "max_edges_replaced": max(s["canonical_edges_replaced"] for _, s, _ in samples),
        "mean_edges_replaced": sum(s["canonical_edges_replaced"] for _, s, _ in samples) / n,
        "min_opening_candidates": min(o["candidate_swaps"] for _, _, o in samples),
        "max_opening_candidates": max(o["candidate_swaps"] for _, _, o in samples),
        "warning": "Finite chains started at the canonical graph; mixing and uniformity are not established.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(structural_audit(), indent=2, sort_keys=True))
```

## Bound source: run_control.py

```python
"""Run a constrained-wiring follow-up with the archived LIFETIME-5 engine.

Each worker saves the complete summaries generated by that engine for one graph
and seed. This is a same-engine controlled experiment, not a reimplementation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import lzma
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'work/LIFETIME6_COMPACT_EVIDENCE_2026-11-24/sealed_source/experiments/cybergothic'
sys.path.insert(0, str(SOURCE / 'lifetime5'))
os.environ['CG_TOPOLOGY'] = 'canonical'
import expenditure as E  # noqa: E402
import analyse_expenditure as A  # noqa: E402
import legacy_engine as LE  # noqa: E402
from graph_control import CANONICAL, as_adjacency, closed_graph, open_graph  # noqa: E402

FIRST_SEED, COUNT = 92000001, 64


def setup_check():
    actual = frozenset((a, b) for a, bs in LE.numogram_graph().items() for b in bs)
    if actual != CANONICAL:
        raise AssertionError('Archived simulator graph differs from the registered graph')


def run_one(seed, output):
    setup_check()
    directory = Path(output)
    directory.mkdir(parents=True, exist_ok=True)
    closed, stats = closed_graph(seed)
    opened, opening = open_graph(closed, seed)
    original_graph = LE.numogram_graph
    original_init = LE.World.__init__
    files = []
    try:
        for name, edges in [('random_closed', closed), ('random_open', opened)]:
            path = directory / f'{name}_{seed}.json.xz'
            if path.exists():
                existing = json.loads(lzma.decompress(path.read_bytes()))
                if existing['seed'] != seed or existing['graph_name'] != name or \
                        frozenset(tuple(x) for x in existing['edges']) != edges:
                    raise ValueError(f'existing result does not match registered graph: {path}')
                files.append(str(path))
                continue

            expected = as_adjacency(edges)
            LE.numogram_graph = lambda: dict(expected)

            def checked_init(world, *args, **kwargs):
                original_init(world, *args, **kwargs)
                if world.graph != expected:
                    raise AssertionError('world failed to receive assigned graph')

            LE.World.__init__ = checked_init
            result = E.run_seed(seed)
            compact = A.summarize_seed(result)
            record = {'seed': seed, 'graph_name': name, 'edges': sorted(edges),
                      'closed_generation': stats, 'opening': opening if name == 'random_open' else None,
                      'summary': compact, 'engine_result': result}
            payload = (json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
            compressed = lzma.compress(payload, preset=6)
            fd, temp_name = tempfile.mkstemp(prefix=path.name+'.', suffix='.tmp', dir=directory)
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(compressed)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(temp_name, path)
            finally:
                if os.path.exists(temp_name):
                    os.unlink(temp_name)
            files.append(str(path))
    finally:
        LE.numogram_graph = original_graph
        LE.World.__init__ = original_init
    return {'seed': seed, 'files': files,
            'sha256': {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    setup_check()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fs = [pool.submit(run_one, seed, args.output) for seed in range(FIRST_SEED, FIRST_SEED + COUNT)]
        for completed, future in enumerate(as_completed(fs), 1):
            print(json.dumps({'completed': completed, 'total': COUNT, **future.result()}), flush=True)


if __name__ == '__main__':
    main()
```

## Bound source: analyse_control.py

```python
"""Seed-paired analysis of the registered closed-furnace comparison."""
from __future__ import annotations
import argparse
import json
import lzma
import math
import random
from pathlib import Path

FIRST_SEED = 92000001
COUNT = 64
BOOTSTRAPS = 20000
BOOTSTRAP_SEED = 'closed-furnace-control-v1-2026-12-07'
PERIODS = ('P2', 'P12', 'P48', 'STABLE')
METRICS = ('entropy', 'net_sink_rate_per_1000_agent_time', 'mean_positive_energy',
           'fission_births', 'living_at_horizon')


def read_xz(path):
    with lzma.open(path, 'rt', encoding='utf8') as f:
        return json.load(f)


def value(row, period, metric):
    return sum(row['arms'][f'{period}_{i}'][metric] for i in (0, 1)) / 2


def summary(row):
    vals = {m: {p: value(row, p, m) for p in PERIODS} for m in METRICS}
    for m in METRICS:
        if not all(math.isfinite(x) for x in vals[m].values()):
            raise ValueError(f'Non-finite outcome for {m}')
    h = vals['entropy']
    sink, reserve = vals['net_sink_rate_per_1000_agent_time'], vals['mean_positive_energy']
    contrasts = {'H_P2_minus_P12': h['P2'] - h['P12'],
                 'H_P2_minus_P48': h['P2'] - h['P48'],
                 'H_P2_minus_STABLE': h['P2'] - h['STABLE'],
                 'net_sink': sink['P2'] - (sink['P48'] + sink['STABLE']) / 2,
                 'reserve': reserve['P2'] - (reserve['P48'] + reserve['STABLE']) / 2}
    return vals, contrasts


def interval(sorted_values, alpha):
    n = len(sorted_values)
    return [sorted_values[int(alpha*n/2)], sorted_values[int((1-alpha/2)*n)-1]]


def analyse(rows, nboot=BOOTSTRAPS):
    if len(rows) != COUNT or {r['seed'] for r in rows} != set(range(FIRST_SEED, FIRST_SEED+COUNT)):
        raise ValueError('Missing, duplicate or unexpected seed')
    rows = sorted(rows, key=lambda row: row['seed'])
    arms = ('canonical_closed', 'random_closed', 'random_open')
    seed_data = [{name: summary(row[name]) for name in arms} for row in rows]
    comparisons = [('random_closed_minus_canonical', 'random_closed', 'canonical_closed'),
                   ('random_open_minus_closed', 'random_open', 'random_closed')]
    keys = ('H_P2_minus_P12', 'H_P2_minus_P48', 'H_P2_minus_STABLE', 'net_sink', 'reserve')
    vectors = {f'{name}:{key}': [x[a][1][key] - x[b][1][key] for x in seed_data]
               for name, a, b in comparisons for key in keys}
    means = {name: {m: {p: sum(x[name][0][m][p] for x in seed_data)/COUNT for p in PERIODS}
                    for m in METRICS} for name in arms}
    rng = random.Random(BOOTSTRAP_SEED)
    boot = {k: [] for k in vectors}
    for _ in range(nboot):
        indices = [rng.randrange(COUNT) for _ in range(COUNT)]
        for k, v in vectors.items():
            boot[k].append(sum(v[i] for i in indices)/COUNT)
    results = {}
    for k, v in vectors.items():
        ordered = sorted(boot[k])
        lo = sum(x <= 0 for x in ordered)
        hi = sum(x >= 0 for x in ordered)
        p = min(1.0, 2*(1+min(lo, hi))/(nboot+1))
        results[k] = {'mean': sum(v)/COUNT, 'interval95': interval(ordered, .05),
                      'interval97_5': interval(ordered, .025), 'p_two_sided': p}
    primary = [f'{name}:H_P2_minus_P12' for name, _, _ in comparisons]
    ranked = sorted(primary, key=lambda k: (results[k]['p_two_sided'], k))
    remaining, blocked = len(primary), False
    for k in ranked:
        threshold = .05 / remaining
        reject = not blocked and results[k]['p_two_sided'] <= threshold
        results[k]['holm_threshold'] = threshold
        results[k]['holm_reject'] = reject
        if not reject:
            blocked = True
        remaining -= 1
    return {'seed_clusters': COUNT, 'bootstrap_resamples': nboot, 'bootstrap_seed': BOOTSTRAP_SEED,
            'means': means, 'comparisons': results,
            'interpretation': 'Only the two P2-minus-P12 graph contrasts are co-primary; others are exploratory.'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--baseline', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    baseline = {x['seed']: x for x in json.loads(a.baseline.read_text())}
    rows = []
    for seed in range(FIRST_SEED, FIRST_SEED+COUNT):
        closed = read_xz(a.results / f'random_closed_{seed}.json.xz')
        opened = read_xz(a.results / f'random_open_{seed}.json.xz')
        for record, name in ((closed, 'random_closed'), (opened, 'random_open')):
            if record['seed'] != seed or record['graph_name'] != name:
                raise ValueError('Wrong seed or graph in saved result')
        # Supply sequences should be the same across graphs for each seed,
        # period and mirror. This is checked rather than assumed.
        for period in PERIODS:
            for mirror in (0, 1):
                k = f'{period}_{mirror}'
                x = closed['engine_result']['arms'][k]['supply_schedule_sha256']
                y = opened['engine_result']['arms'][k]['supply_schedule_sha256']
                if x != y:
                    raise ValueError(f'Supply schedule differs between graphs for {seed}, {k}')
        rows.append({'seed': seed, 'canonical_closed': baseline[seed],
                     'random_closed': closed['summary'], 'random_open': opened['summary']})
    result = analyse(rows)
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(result['comparisons'], indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
```

## Bound source: run_birth.py

```python
"""Fresh-seed follow-up of the original R6 birth contrast."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'work/CYBERGOTHIC_VIRAL_STOP_EVIDENCE_2026-11-15'
sys.path.insert(0, str(SOURCE))
import stop_trial  # noqa: E402

FIRST, COUNT = 184000001, 300


def run_one(seed, output):
    path = Path(output) / f'seed_{seed}.json'
    if path.exists():
        row = json.loads(path.read_text())
        if row['seed'] != seed:
            raise ValueError('Existing result has incorrect seed')
    else:
        row = stop_trial.run_seed(seed, retain=False)
        payload = (json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
        fd, temp = tempfile.mkstemp(prefix=path.name+'.', dir=path.parent)
        try:
            with os.fdopen(fd, 'wb') as out:
                out.write(payload)
                out.flush()
                os.fsync(out.fileno())
            os.replace(temp, path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    return {'seed': seed, 'eligible': row['eligible'],
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_one, s, args.output) for s in range(FIRST, FIRST+COUNT)]
        for index, future in enumerate(as_completed(jobs), 1):
            print(json.dumps({'completed': index, 'total': COUNT, **future.result()}), flush=True)


if __name__ == '__main__':
    main()
```

## Bound source: analyse_birth.py

```python
"""Predefined analysis of the R6 birth follow-up."""
from __future__ import annotations
import argparse
import json
import random
from collections import Counter
from pathlib import Path

FIRST, COUNT = 184000001, 300
RESAMPLES = 20000
ARMS = ('intact_transfer', 'ruptured_transfer', 'active_transfer')


def analyse(rows):
    if len(rows) != COUNT or {r['seed'] for r in rows} != set(range(FIRST, FIRST+COUNT)):
        raise ValueError('Cohort must contain all registered seeds once')
    rows = sorted(rows, key=lambda x: x['seed'])
    selected = [r for r in rows if r['eligible']]
    if not selected:
        raise ValueError('No qualifying encounters')
    n = len(selected)
    totals, survival = Counter(), Counter()
    vectors = {'ruptured_minus_intact': [], 'active_minus_intact': []}
    for row in selected:
        outcomes = row['outputs']
        births = {arm: outcomes[arm]['long']['descendant_births'] for arm in ARMS}
        for arm in ARMS:
            totals[arm] += births[arm]
            survival[arm] += bool(outcomes[arm]['long']['survived'])
        vectors['ruptured_minus_intact'].append(births['ruptured_transfer']-births['intact_transfer'])
        vectors['active_minus_intact'].append(births['active_transfer']-births['intact_transfer'])
    rng = random.Random('R6-birth-silence-v1-2026-12-07')
    distributions = {name: [] for name in vectors}
    for _ in range(RESAMPLES):
        sample = [rng.randrange(n) for _ in range(n)]
        for name, vals in vectors.items():
            distributions[name].append(sum(vals[i] for i in sample)/n)
    result = {}
    for name, vals in vectors.items():
        ordered = sorted(distributions[name])
        result[name] = {'mean': sum(vals)/n,
                        'interval95': [ordered[int(.025*RESAMPLES)], ordered[int(.975*RESAMPLES)-1]],
                        'one_sided_p': (1+sum(v <= 0 for v in ordered))/(RESAMPLES+1)}
    joint_p = max(v['one_sided_p'] for v in result.values())
    return {'screened': COUNT, 'eligible': n, 'birth_totals': dict(totals),
            'original_recipient_survivals': dict(survival), 'contrasts': result,
            'joint_p': joint_p,
            'joint_supported': joint_p <= .05 and all(v['mean'] > 0 for v in result.values()),
            'resamples': RESAMPLES,
            'bootstrap_seed': 'R6-birth-silence-v1-2026-12-07'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    rows = [json.loads((a.results / f'seed_{seed}.json').read_text())
            for seed in range(FIRST, FIRST+COUNT)]
    result = analyse(rows)
    a.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
```
