# CyberGothic R4 preregistration — 7 December 2026
This public GitHub record predates the fixed 300-population outcome cohort. It is not an RFC 3161 timestamp. The eight inspected development seeds, fixture and pre-outcome source amendment are disclosed in the plan below. The full ecological implementation remains the original hybrid engine, not an independent reimplementation.
# R4 dangerous instruction and pointer phase: fixed pre-outcome plan

This plan is fixed before the 300 outcome populations are run. The
implementation passed manufactured one-action fixtures, then ran eight
disjoint development seeds 185099901–185099908: four had an eligible
dangerous-opcode checkpoint. These covered shrapnel, overclock and catastrophe;
all 16 corresponding arms passed neutral-forage, execution/suppression,
pointer and common-environment checks. No host died during its single treated
action. After the first development run, event-count assertions and audit fields
were added; the eight development seeds were rerun and reproduced byte for byte
in a second full run. The development outcomes and source change are disclosed;
the development seeds are excluded from the fixed outcome cohort. The fixture
deliberately sets code and opcode and is not an efficacy result.

## Causal question

In the original R4 test, the slide and jump differed simultaneously in the
instruction executed and in the next pointer position. At a natural qualified
delivery, follow the original slide policy for up to 24 model-time units until
the first *target* action for which a blocked cassette digit is followed by a
runnable dangerous opcode (overclock, shrapnel or catastrophe). Avoid an
action at which the study's own echo would be due. Freeze the state immediately
before that action. This is a post-delivery but pre-treatment selection; report
the screened and eligible counts, and do not generalize automatically beyond
these selected encounters.

Fork that identical state into four arms. Every branch addresses the same
next-runnable dangerous opcode and uses the original neutral-foraging rule for
that action. One factor either executes that opcode or suppresses it. The
second factor retains the natural jump-style next pointer or shifts it by the
number of positions between the blocked and candidate instructions, giving a
slide-like next pointer. Both factors are applied to a *single* action, after
which all branches use the ordinary R4 slide policy. Count immediate deaths;
a dead host cannot have a next pointer. Record genome length changes and the
actual assigned pointer so the index intervention can be audited.

This separates the immediate manipulation of opcode execution from the
post-action pointer intervention at a common checkpoint. It does not hold
future natural opcode exposure fixed, nor prove a decomposition of the
original repeated slide-versus-jump policy. The program uses the original
hybrid R4 ecology; a canonical-mode counterpart would require separate
engineering and validation.

## Outcome and cohort

The cohort is 300 fixed populations with seeds
185000001–185000300. For each, select the first eligible donor-context delivery
using the original R4 screening rules, before any treatment. If no delivery or
no qualifying dangerous opportunity occurs in the deadline, record the reason;
do not replace the population. Follow the original recipient for 24 model-time
units from the selected action, without counting a later descendant as the
original survivor.

Use per-eligible-population paired survival differences: (1) suppressed minus
executed, averaged over both pointer assignments; (2) slide-like minus
jump-like, averaged over execution assignments. They are co-primary, two-sided
tests with 20,000 population-cluster bootstrap resamples and Holm adjustment
across the two. Report estimates in percentage points and unadjusted 95% and
Bonferroni 97.5% intervals; the bootstrap RNG label is
`r4-factorial-v1-2026-12-07`. Report the exposure-by-phase interaction, the
immediate model heat, immediate death, later cause of death and assigned
pointer as exploratory. Reuse the same resampled seed indices in every arm.

This cohort size is not a demonstrated power calculation. An inconclusive
interval is not evidence of no effect. Verify separately that all eligible
branches receive the same state, selected opcode, neutral forage and
environment tape, and that suppression prevents the selected operation.

## Bound source and reference hashes
* `r4_factorial.py` — SHA-256 `0e29977eee357dc38596de42e59b7f92e52cb9da9edf626512819568f88523dc`
* `run_r4.py` — SHA-256 `ecb5e07db893377c3e0909feaa310acf01195ca6e985612dd620fc4751cfa176`
* `analyse_r4.py` — SHA-256 `726e0fd80556e6a98a9bb8ad13d8a7933b947a1b669b9bd2d4d62fa3eb19ad5e`
* `test_r4_factorial.py` — SHA-256 `d048a5cf3a00c8eb878ddc595aabc50b3613884c9372fea680057f0865ed586c`
* `DONOR_CONTEXT_MANIFEST_SHA256.json` — SHA-256 `5752543d32595bbc7550378620507d6504159cfae52f55a76eeca676f4a27264`

## Source: r4_factorial.py

```python
"""Developmental 2x2 intervention at an R4 dangerous-opcode opportunity.

The original hybrid ecology is imported unchanged. This is a prototype, not
yet a registered or run study. A single blocked action is manipulated, then
all branches return to the same slide policy. The experiment is limited to
the intervention and cannot by itself decompose the whole original R4 effect.
"""
from __future__ import annotations
import copy
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'work/CYBERGOTHIC_DONOR_CONTEXT_EVIDENCE_2026-11-15'
sys.path.insert(0, str(SOURCE))
import donor_context_study as D  # noqa: E402
from encounter_trial import find_encounter, finish_delivery  # noqa: E402
from legacy_engine import matrix_address  # noqa: E402
from reactor import digest  # noqa: E402
from strict_trial import create_strict_root  # noqa: E402

DANGEROUS = frozenset(('overclock', 'shrapnel', 'catastrophe'))


def pointer_shift(slide_ip, jump_ip, before_length, post_ip, after_length, phase):
    """Set the next pointer relative to the natural jump action's post-state.

    A change in genome length is recorded by the caller; this integer-index
    operation does not assert that a position has the same ancestry afterwards.
    """
    if phase not in ('slide_like', 'jump_like'):
        raise ValueError('unknown phase')
    if min(before_length, after_length) <= 0:
        raise ValueError('empty genome')
    displacement = (jump_ip-slide_ip) % before_length
    return ((post_ip-displacement) if phase == 'slide_like' else post_ip) % after_length


class PauseAtDanger(Exception):
    pass


class FactorRuntime(D.ContextRuntime):
    """Capture one common pre-action state and apply one assigned intervention."""
    def __init__(self, *args, **kwargs):
        self.capture_enabled = True
        self.capture = None
        self.treatment = None
        self.in_treatment = False
        self.treatment_record = None
        super().__init__(*args, **kwargs)

    def forage(self, agent):
        # Both arms receive the original neutral-foraging rule for this action.
        if self.in_treatment and agent.ident == self.target:
            previous = self._nop_id
            self._nop_id = agent.ident
            try:
                return super().forage(agent)
            finally:
                self._nop_id = previous
        return super().forage(agent)

    def execute(self, agent, op, operand):
        if self.in_treatment and agent.ident == self.target and not self.treatment['execute']:
            previous = self._nop_id
            self._nop_id = agent.ident
            try:
                return super().execute(agent, op, operand)
            finally:
                self._nop_id = previous
        return super().execute(agent, op, operand)

    def act(self, agent):
        if self.treatment is not None and agent.ident == self.target:
            return self.apply_treatment(agent)
        if self.capture_enabled and agent.ident == self.target:
            # Avoid a capture before a scheduled echo, which inserts code and
            # would otherwise change the common pre-action genome.
            next_count = self.target_action_count+1
            echo_due = next_count >= 4 and (next_count-4) % 3 == 0
            slide = D.choose_slide(agent, self.mode, self.groups, self.offset)
            jump = D.choose_instruction(agent, self.mode, self.groups)
            if not echo_due and slide['kind'] == 'nop' and jump['ip'] is not None:
                operand = int(agent.genome[jump['ip']])
                op = self.world.matrix[matrix_address(agent.zone, operand)]
                if op in DANGEROUS:
                    self.capture = {'target': agent.ident, 'slide_ip': slide['ip'],
                                    'jump_ip': jump['ip'], 'genome_length': len(agent.genome),
                                    'opcode': op, 'operand': operand, 'zone': agent.zone,
                                    'time': self.world.now}
                    raise PauseAtDanger()
        return super().act(agent)

    def apply_treatment(self, agent):
        assigned = self.treatment
        cap = self.capture
        if cap is None or agent.ident != cap['target']:
            raise AssertionError('treatment does not match capture')
        current = self.world.matrix[matrix_address(agent.zone, int(agent.genome[cap['jump_ip']]))]
        if current != cap['opcode'] or current not in DANGEROUS:
            raise AssertionError('candidate differs from common pre-action state')
        self.target_action_count += 1
        self._selected[agent.ident] = {'before_ip': agent.ip, 'ip': cap['jump_ip'],
                                       'kind': 'factorial_danger', 'skipped': []}
        agent.ip = cap['jump_ip']
        self.in_treatment = True
        try:
            self._act(agent)
        finally:
            self.in_treatment = False
            self._selected.pop(agent.ident, None)
        live = self.world.agents.get(cap['target'])
        post_natural = live.ip if live else None
        after_length = len(live.genome) if live else None
        if live:
            live.ip = pointer_shift(cap['slide_ip'], cap['jump_ip'], cap['genome_length'],
                                    live.ip, after_length, assigned['phase'])
        self.treatment_record = {'candidate': copy.deepcopy(cap), **assigned,
                                 'alive_after_action': bool(live),
                                 'heat_after_action': agent.heat,
                                 'post_natural_ip': post_natural,
                                 'post_intervention_ip': live.ip if live else None,
                                 'after_length': after_length,
                                 'genome_length_changed': after_length != cap['genome_length'] if live else None}
        self.world.emit('r4_factorial_treatment', **self.treatment_record)
        self.treatment = None
        self.capture_enabled = False


def first_qualifying_encounter(seed):
    world = create_strict_root(seed)
    seen, exclusions = set(), Counter()
    for phase, limit in (('before', 90.), ('after', 198.)):
        if phase == 'after':
            world.advance(until_time=126.)
        while True:
            enc = find_encounter(world, seen, world.contacted_packets, limit, exclusions)
            if enc is None:
                break
            packet = world.packets[enc.packet]
            alternatives = copy.deepcopy(packet['alternatives'])
            if not packet['candidate_info']['selection_had_experience']:
                exclusions['no_donor_experience'] += 1
            elif len(alternatives['experienced']['code']) != 4:
                exclusions['non_four_digit_payload'] += 1
            elif len(world.agents[enc.recipient].genome)+5 > world.cfg.max_genome:
                exclusions['promoter_cap_would_truncate'] += 1
            else:
                provenance = D.donor_provenance(world, packet)
                if provenance['peak_intake'] > 0:
                    return world, enc, alternatives, provenance, dict(exclusions)
                exclusions['no_positive_donor_uptake'] += 1
            finish_delivery(world, enc.packet, enc.recipient)
    return None, None, None, None, dict(exclusions)


def run_seed(seed):
    root, enc, alternatives, provenance, exclusions = first_qualifying_encounter(seed)
    if root is None:
        return {'seed': seed, 'eligible': False, 'reason': 'no_qualifying_delivery', 'exclusions': exclusions}
    old = D.ContextRuntime
    try:
        D.ContextRuntime = FactorRuntime
        world, runtime = D.prepare_branch(root, enc, alternatives, provenance['productive_zone'], 'productive_slide')
    finally:
        D.ContextRuntime = old
    try:
        world.advance(until_time=enc.time+24.)
    except PauseAtDanger:
        pass
    else:
        return {'seed': seed, 'eligible': False, 'reason': 'no_dangerous_block_before_deadline',
                'exclusions': exclusions}
    if runtime.capture is None:
        raise AssertionError('pause lacked capture')
    baseline = digest({'world': world.snapshot(), 'runtime': runtime.snapshot()})
    outcomes = {}
    for phase in ('slide_like', 'jump_like'):
        for execute in (False, True):
            clone, monitor = copy.deepcopy((world, runtime))
            if getattr(clone.act, '__self__', None) is not monitor:
                raise AssertionError('deep-copy broke runtime binding')
            if digest({'world': clone.snapshot(), 'runtime': monitor.snapshot()}) != baseline:
                raise AssertionError('branches did not share the pre-action state')
            monitor.capture_enabled = False
            monitor.treatment = {'phase': phase, 'execute': execute}
            event_start = len(clone.log)
            clone.act(clone.agents[monitor.target])  # the paused event has already been popped
            if monitor.treatment_record is None:
                raise AssertionError('intervention was not applied')
            treatment_events = clone.log[event_start:]
            target_events = [e for e in treatment_events if e.get('agent') == monitor.target]
            harvests = [e for e in target_events if e['event'] == 'field_harvest']
            actual_event = {'catastrophe': 'ampy_feedback'}.get(runtime.capture['opcode'], runtime.capture['opcode'])
            realized = [e for e in target_events if e['event'] == actual_event]
            noops = [e for e in target_events if e['event'] == 'promoter_nop']
            if len(harvests) != 1 or not harvests[0].get('neutralized'):
                raise AssertionError('the selected action did not use neutral foraging')
            if len(realized) != int(execute) or len(noops) != int(not execute):
                raise AssertionError('dangerous opcode execution/suppression did not match assignment')
            monitor.treatment_record['audit'] = {'neutral_forage_event': harvests[0],
                                                  'dangerous_opcode_events': len(realized),
                                                  'suppression_events': len(noops)}
            clone.advance(until_time=runtime.capture['time']+24.)
            key = f'{phase}_{"execute" if execute else "suppress"}'
            outcomes[key] = {'intervention': monitor.treatment_record,
                             'survived_24': monitor.target in clone.agents,
                             'death': monitor.death,
                             'environment': monitor.environment,
                             'state_sha256': digest(clone.snapshot()),
                             'event_sha256': digest(clone.log)}
    futures = [x['environment'] for x in outcomes.values()]
    if any(t != futures[0] for t in futures):
        raise AssertionError('environment tapes diverged')
    return {'seed': seed, 'eligible': True, 'fork_sha256': baseline,
            'capture': runtime.capture, 'exclusions': exclusions, 'outcomes': outcomes}
```

## Source: run_r4.py

```python
"""R4 runner with disjoint development and outcome cohorts."""
import argparse
import json
import os
from pathlib import Path
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
import r4_factorial as R

DEVELOPMENT = (185099901, 8)
REGISTERED = (185000001, 300)


def run_one(seed, output):
    path = Path(output)/f'seed_{seed}.json'
    if path.exists():
        row = json.loads(path.read_text())
        if row['seed'] != seed:
            raise ValueError('existing file has wrong seed')
    else:
        row = R.run_seed(seed)
        payload = (json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
        fd, name = tempfile.mkstemp(prefix=path.name+'.', dir=path.parent)
        try:
            with os.fdopen(fd, 'wb') as out:
                out.write(payload)
                out.flush()
                os.fsync(out.fileno())
            os.replace(name, path)
        finally:
            if os.path.exists(name):
                os.unlink(name)
    return {'seed': seed, 'eligible': row['eligible'], 'reason': row.get('reason')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('--workers', type=int, default=4)
    cohort = ap.add_mutually_exclusive_group(required=True)
    cohort.add_argument('--development-only', action='store_true')
    cohort.add_argument('--registered-cohort', action='store_true')
    args = ap.parse_args()
    first, count = DEVELOPMENT if args.development_only else REGISTERED
    args.output.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_one, s, args.output) for s in range(first, first+count)]
        for i, job in enumerate(as_completed(jobs), 1):
            print(json.dumps({'completed': i, 'total': count, **job.result()}), flush=True)


if __name__ == '__main__':
    main()
```

## Source: analyse_r4.py

```python
"""Candidate paired analysis for the draft R4 factorial experiment."""
import json
import random
from collections import Counter

FIRST, COUNT, RESAMPLES = 185000001, 300, 20000
BOOTSTRAP_SEED = 'r4-factorial-v1-2026-12-07'


def analyse(rows):
    if len(rows) != COUNT or {r['seed'] for r in rows} != set(range(FIRST, FIRST+COUNT)):
        raise ValueError('incomplete, duplicate or unexpected cohort')
    eligible = [r for r in sorted(rows, key=lambda r: r['seed']) if r['eligible']]
    if not eligible:
        raise ValueError('no qualifying opportunities')
    n = len(eligible)
    names = ('slide_like_suppress', 'slide_like_execute', 'jump_like_suppress', 'jump_like_execute')
    totals, heats = Counter(), {k: [] for k in names}
    vec = {'suppression_minus_execution': [], 'slide_minus_jump': [], 'interaction': []}
    for row in eligible:
        d = row['outcomes']
        y = {k: int(d[k]['survived_24']) for k in names}
        for k in names:
            totals[k] += y[k]
            heats[k].append(d[k]['intervention']['heat_after_action'])
        vec['suppression_minus_execution'].append(((y[names[0]]+y[names[2]])-(y[names[1]]+y[names[3]]))/2)
        vec['slide_minus_jump'].append(((y[names[0]]+y[names[1]])-(y[names[2]]+y[names[3]]))/2)
        vec['interaction'].append((y[names[0]]-y[names[1]])-(y[names[2]]-y[names[3]]))
    rng = random.Random(BOOTSTRAP_SEED)
    boot = {k: [] for k in vec}
    for _ in range(RESAMPLES):
        ix = [rng.randrange(n) for _ in range(n)]
        for k, values in vec.items():
            boot[k].append(100*sum(values[i] for i in ix)/n)
    estimates = {}
    for k, values in vec.items():
        v = sorted(boot[k]); lo = sum(x <= 0 for x in v); hi = sum(x >= 0 for x in v)
        estimates[k] = {'mean_pp': 100*sum(values)/n,
                        'interval95_pp': [v[int(.025*RESAMPLES)],v[int(.975*RESAMPLES)-1]],
                        'interval97_5_pp': [v[int(.0125*RESAMPLES)],v[int(.9875*RESAMPLES)-1]],
                        'p_two_sided': min(1.,2*(1+min(lo,hi))/(RESAMPLES+1))}
    pkeys = ('suppression_minus_execution', 'slide_minus_jump')
    ranked = sorted(pkeys, key=lambda k:(estimates[k]['p_two_sided'],k))
    blocked = False
    for i, k in enumerate(ranked):
        alpha = .05/(2-i)
        reject = not blocked and estimates[k]['p_two_sided'] <= alpha
        estimates[k].update({'holm_threshold': alpha,'holm_reject': reject})
        blocked |= not reject
    reasons = Counter(r.get('reason') for r in rows if not r['eligible'])
    return {'screened': COUNT, 'eligible': n, 'ineligible_reasons': dict(reasons),
            'survivor_counts': dict(totals), 'mean_heat_after_action': {k:sum(v)/n for k,v in heats.items()},
            'comparisons': estimates,'resamples': RESAMPLES,'bootstrap_seed': BOOTSTRAP_SEED}


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('--results',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
    a=p.parse_args()
    rows=[json.loads((a.results/f'seed_{s}.json').read_text()) for s in range(FIRST,FIRST+COUNT)]
    result=analyse(rows)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True,indent=2))
```

## Source: test_r4_factorial.py

```python
"""Development fixtures only; no registered outcome seed is used."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r4_factorial as F
from promoter_study import TAG_BASE
from strict_trial import create_strict_root


class FactorialFixture(unittest.TestCase):
    def test_pointer_rule_wraps_and_rejects_invalid_phase(self):
        self.assertEqual(F.pointer_shift(1, 5, 6, 0, 6, 'slide_like'), 2)
        self.assertEqual(F.pointer_shift(1, 5, 6, 0, 6, 'jump_like'), 0)
        self.assertEqual(F.pointer_shift(5, 1, 6, 2, 8, 'slide_like'), 0)
        with self.assertRaises(ValueError):
            F.pointer_shift(1, 2, 3, 0, 3, 'unknown')

    def test_one_common_candidate_two_phases_and_execution(self):
        # Disclosed manufactured fixture derived from the existing R4 test;
        # it is not an encounter or a statistical experiment.
        world = create_strict_root(35991)
        target = next(iter(world.agents.values()))
        target.zone, target.ip = 4, 0
        target.genome = '312347'
        target.origins = [TAG_BASE-i for i in range(5)] + [99]
        target.energy, target.heat, target.age = 5., 1., 0
        world.minds[target.ident]['intent_ttl'] = 0
        world.matrix[F.matrix_address(target.zone, 7)] = 'overclock'
        alts = {'experienced': {'code': '1234'}, 'shuffled': {'code': '4321'}}
        runtime = F.FactorRuntime(world, target.ident, alts, 3, 'zone', 'slide', world.now)
        with self.assertRaises(F.PauseAtDanger):
            world.act(target)
        self.assertEqual(runtime.capture['opcode'], 'overclock')
        self.assertEqual((runtime.capture['slide_ip'], runtime.capture['jump_ip']), (1, 5))
        results = {}
        for phase in ('slide_like', 'jump_like'):
            for execute in (False, True):
                w, r = copy.deepcopy((world, runtime))
                self.assertIs(w.act.__self__, r)
                r.capture_enabled = False
                r.treatment = {'phase': phase, 'execute': execute}
                a = w.agents[target.ident]
                start = len(w.log)
                with patch.object(w.rng, 'random', return_value=1.0):
                    w.act(a)
                events = w.log[start:]
                harvest = [e for e in events if e['event']=='field_harvest' and e.get('agent')==a.ident]
                self.assertEqual(len(harvest), 1)
                self.assertTrue(harvest[0]['neutralized'])
                self.assertEqual(sum(e['event']=='overclock' and e.get('agent')==a.ident for e in events), int(execute))
                self.assertEqual(sum(e['event']=='promoter_nop' and e.get('agent')==a.ident for e in events), int(not execute))
                results[phase, execute] = (a.ip, a.heat, harvest[0]['focus'], harvest[0]['intake'])
        for phase in ('slide_like', 'jump_like'):
            self.assertAlmostEqual(results[phase, True][1]-results[phase, False][1], 1.1)
            self.assertEqual(results[phase, True][2:], results[phase, False][2:])
        for execute in (False, True):
            self.assertEqual(results['slide_like', execute][0], 2)
            self.assertEqual(results['jump_like', execute][0], 0)


if __name__ == '__main__':
    unittest.main()
```
