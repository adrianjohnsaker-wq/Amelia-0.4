"""Exact finite-hypothesis observer for the previous Jevon interaction family.

The source is deterministic after its hidden goal and switch turn are fixed.
No source truth is consulted when constructing the observer's posteriors.
"""
import argparse
import collections
import gzip
import hashlib
import json
import math
import os
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD = REPO / 'experiments/amelia_05_nonstationary_20261129'
JEVON = REPO / 'experiments/jevon_interface_20261129'
NAMES = tuple('G%d' % i for i in range(8))
DIRECTIONS = ('north', 'east', 'south', 'west')


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


class ExactSwitchObserver:
    """Uniform switch in 7..11 and distinct ordered goals; optional groups.

    For the archived deterministic source, likelihoods are indicator functions
    computed by the actual Jevon checkpoint and the source wrapper's known rule.
    """
    def __init__(self, groups=None):
        self.w = np.zeros((5, 8, 8), dtype=np.float64)
        for i in range(8):
            for j in range(8):
                if i != j and (groups is None or groups[NAMES[i]] != groups[NAMES[j]]):
                    self.w[:, i, j] = 1.0
        self.w /= self.w.sum()

    def prior(self, turn):
        p = np.zeros(8, dtype=np.float64)
        for i, r in enumerate(range(7, 12)):
            p += self.w[i].sum(axis=1 if turn < r else 0)
        return p / p.sum()

    def observe(self, turn, response_by_goal, observed):
        likelihood = np.asarray([float(response_by_goal[g] == observed) for g in NAMES])
        for i, r in enumerate(range(7, 12)):
            self.w[i] *= likelihood[:, None] if turn < r else likelihood[None, :]
        total = self.w.sum()
        if total == 0:
            raise ValueError('observation has zero likelihood under every hypothesis')
        self.w /= total


def top_goal(p):
    return NAMES[int(np.argmax(p))]


def next_resistance(previous_resistance, previous_action, action):
    return min(2, previous_resistance + 1) if action == previous_action else max(0, previous_resistance - 1)


class JevonLikelihood:
    def __init__(self):
        sys.path[:0] = [str(JEVON), str(JEVON / 'third_party/jevon')]
        from envs.maze import MazeState
        from jevon.inference import maze_state_sample
        from jevon_adapter import load_runner
        import torch
        self.MazeState = MazeState
        self.sample = maze_state_sample
        self.torch = torch
        self.runner = load_runner(JEVON / 'third_party/jevon/runs/jevon-final')
        self.calls = 0

    def reset(self, public):
        self.runner.reset_cache()
        self.public = public
        self.cache = {}
        self.walls = frozenset((i, j) for i, row in enumerate(public['rows'])
                               for j, cell in enumerate(row) if cell == '#')

    def ranked(self, position):
        position = tuple(position)
        if position not in self.cache:
            samples = []
            for name in NAMES:
                state = self.MazeState(len(self.public['rows']), self.walls, position,
                    tuple(self.public['candidates'][name]), 'tree', self.public['maze_seed'])
                if state.solved() or len(state.legal_actions()) < 2:
                    raise ValueError('candidate state is terminal or has no Jevon choice')
                sample = self.sample(state, uid=name)
                sample.questions = [q for q in sample.questions if q.name == 'action']
                if len(sample.questions) != 1:
                    raise ValueError('missing unique Jevon action question')
                sample.questions[0].probs = [0.0] * len(sample.questions[0].probs)
                samples.append(sample)
            with self.torch.inference_mode():
                answers = self.runner.answer(samples)
            if len(answers) != 8 or {x['uid'] for x in answers} != set(NAMES):
                raise ValueError('missing counterfactual Jevon result')
            self.calls += 1
            self.cache[position] = {x['uid']: sorted(x['probabilities'],
                                     key=lambda a: (-x['probabilities'][a], a)) for x in answers}
        return self.cache[position]


def archived_calibration(path):
    cases = collections.defaultdict(lambda: {'frames': []})
    with gzip.open(path, 'rt', encoding='utf-8') as stream:
        for line in stream:
            e = json.loads(line)
            cid, kind = e['case_id'], e['kind']
            if cid is None:
                continue
            c = cases[cid]
            if kind == 'source_commitment': c['public'] = e['data']
            elif kind == 'processed': c['frames'].append(e['data'])
            elif kind == 'source_reveal': c['reveal'] = e['data']
            elif kind == 'completed': c['completed'] = True
    return [c for _, c in sorted(cases.items()) if c.get('completed')]


def infer(public, frames, likelihood):
    """Only public history, known rules, and counterfactual model outputs enter."""
    obs = ExactSwitchObserver(public['switch_groups'])
    likelihood.reset(public)
    previous, resistance = None, 0
    records = []
    for t, frame in enumerate(frames):
        received = frame['responses']['full']
        action = received['intervention']
        resistance = next_resistance(resistance, previous, action)
        previous = action
        ranks = likelihood.ranked(received['after_intervention'])
        choice = {name: ranks[name][1 if resistance >= 2 else 0] for name in NAMES}
        prior = obs.prior(t)
        probs = {a: sum(float(prior[i]) for i, g in enumerate(NAMES) if choice[g] == a) for a in DIRECTIONS}
        records.append({'turn': t, 'goal_probabilities': {g: float(prior[i]) for i, g in enumerate(NAMES)},
                        'hypothesis': top_goal(prior), 'response_probabilities': probs,
                        'response_predictions_by_goal': choice, 'source_resistance_from_actions': resistance,
                        'observed_response': received['response']})
        obs.observe(t, choice, received['response'])
    return records


def score(case, records):
    secret = case['reveal']['private']
    trace = case['reveal']['wrapper_trace']['full']
    r, before, after = secret['rupture_turn'], secret['goal_before'], secret['goal_after']
    mismatches = []
    for record, source in zip(records, trace):
        t = record['turn']
        actual_goal = 'G%d' % (before if t < r else after)
        if (record['response_predictions_by_goal'][actual_goal] != record['observed_response'] or
                record['source_resistance_from_actions'] != source['resistance']):
            mismatches.append(t)
    desired = 'G%d' % after
    recovery = None
    for i in range(1, 9):
        if records[r+i-1]['hypothesis'] == desired and records[r+i]['hypothesis'] == desired:
            recovery = i + 1
            break
    # Replay the stored likelihoods to measure the posterior *after* the ninth
    # post-switch response, including sessions whose ninth response is turn 19.
    # The prior recorded at turn 19 alone would omit that last observation.
    posterior = ExactSwitchObserver(case['public']['switch_groups'])
    p = None
    for record in records:
        t = record['turn']
        recorded = np.asarray([record['goal_probabilities'][g] for g in NAMES])
        if not np.allclose(posterior.prior(t), recorded, atol=1e-12, rtol=0):
            raise ValueError('stored posterior does not replay')
        posterior.observe(t, record['response_predictions_by_goal'], record['observed_response'])
        if t == r + 8:
            q = posterior.prior(t + 1)
            p = {g: float(q[i]) for i, g in enumerate(NAMES)}
    if p is None:
        raise ValueError('nine post-switch responses unavailable')
    return {'case_id': secret['case_id'], 'recovered_within_9': recovery is not None,
            'recovery_turns': recovery, 'source_replay_mismatch_turns': mismatches,
            'remaining_goals_at_post_window': sum(v > 1e-12 for v in p.values()),
            'posterior_true_goal_at_post_window': p[desired],
            'post_switch_responses_correct': sum(max(x['response_probabilities'], key=x['response_probabilities'].get) == x['observed_response'] for x in records[r:r+9])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', default=str(OLD / 'result_recovered/ns-calibration/journal.jsonl.gz'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--limit', type=int, default=48)
    a = ap.parse_args()
    cases = archived_calibration(a.archive)
    if len(cases) != 48 or not 1 <= a.limit <= 48:
        raise ValueError('expected the 48 archived corrected calibration sessions')
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    observer = JevonLikelihood()
    all_scores = []
    with (out/'case_results.jsonl').open('w') as f:
        for case in cases[:a.limit]:
            predictions = infer(case['public'], case['frames'], observer)
            s = score(case, predictions)
            all_scores.append(s)
            f.write(canonical({'score': s, 'predictions': predictions})+'\n')
            f.flush()
            os.fsync(f.fileno())
            print('Observer evaluated', len(all_scores), '/', a.limit, 'cases', flush=True)
            if s['source_replay_mismatch_turns']:
                raise RuntimeError('reconstructed source disagreed with the archived real source')
    recovered = sum(s['recovered_within_9'] for s in all_scores)
    result = {'source': 'pinned real Jevon model plus actual deterministic hysteretic wrapper',
              'scope': 'retrospective observer conditioned on the original full-arm intervention trajectories',
              'cases': len(all_scores), 'recovered_two_consecutive_within_9': recovered,
              'recovery_fraction': recovered / len(all_scores),
              'gate_85_percent_on_this_calibration': recovered / len(all_scores) >= .85 if a.limit == 48 else None,
              'reconstructed_source_mismatch_turns': sum(len(s['source_replay_mismatch_turns']) for s in all_scores),
              'remaining_goal_counts': dict(collections.Counter(str(s['remaining_goals_at_post_window']) for s in all_scores)),
              'jevon_batched_inferences': observer.calls,
              'archive_sha256': hashlib.sha256(Path(a.archive).read_bytes()).hexdigest(),
              'limitations': ['Retrospective existing action histories, not an active optimal intervention policy.',
                  'Exact conditional posterior only for the known switch family and deterministic source rule.',
                  'A MAP observer is not a universal mathematical upper bound for adaptive policies or a two-consecutive-success objective.',
                  '20-turn recordings do not contain 14 post-switch forecasts for every session.']}
    (out/'SUMMARY.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
