"""Prospective 20-turn nonstationary source / Amelia 0.4 research series."""
import argparse
import collections
import copy
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'jevon_interface_20261129'
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(PREVIOUS), str(ROOT)]
from adapter import EncounterProcess
sys.path.insert(0, str(HERE))  # the inherited adapter prepends the P3.16 folder
from encoding import encode
from readers import (ACTIONS, NAMES, MazeModel, ChangePointReader, recent_prior, likelihood,
                     distributions, select_actions, num_vector, linguistic_vector,
                     goal_features, model_goals, argmax)

ARMS = ('full', 'no_mesh', 'linguistic', 'history_full', 'history_recent')
MATCHED = ('full', 'no_mesh', 'linguistic', 'history_full', 'history_recent', 'intervention_geometry')
START_ZONES = (1, 2, 4, 5, 7, 8)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        self.file = self.path.open('a', encoding='utf-8')
        self.prev = '0' * 64
        self.seq = 0

    def add(self, kind, case_id, data):
        self.seq += 1
        event = {'seq': self.seq, 'kind': kind, 'case_id': case_id, 'time_ns': time.time_ns(),
                 'previous': self.prev, 'data': data}
        self.prev = sha(event)
        self.file.write(canonical({**event, 'hash': self.prev}) + '\n')
        self.file.flush()
        os.fsync(self.file.fileno())
        return self.prev

    def close(self):
        self.file.close()


class Worker:
    def __init__(self):
        self.p = subprocess.Popen([sys.executable, str(HERE / 'source_worker.py')],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=None,
                                  text=True, bufsize=1)
        line = self.p.stdout.readline()
        if not line or not json.loads(line).get('ready'):
            raise RuntimeError('source did not start')

    def request(self, req):
        self.p.stdin.write(canonical(req) + '\n')
        self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError('source process exited')
        out = json.loads(line)
        if not out.get('ok'):
            raise RuntimeError(out.get('error', 'source failure'))
        return out

    def close(self):
        try:
            self.request({'op': 'quit'})
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()
            self.p.wait()
        finally:
            if self.p.stdin:
                self.p.stdin.close()
            if self.p.stdout:
                self.p.stdout.close()


def state_digest(process):
    d = {k: v for k, v in vars(process).items() if k not in ('governor', 'memory')}
    d['governor'], d['memory'] = vars(process.governor), vars(process.memory)
    return sha(d)


def step_receiver(process, action, response, arm, case_id, turn):
    text = 'Intervention %s. Source response %s.' % (action, response)
    e = encode(text)
    key = 'aq_mesh' if arm == 'full' else 'aq'
    event = {'eventId': '%s-%s-%02d' % (case_id, arm, turn),
             'sourceDigest': hashlib.sha256(text.encode()).hexdigest(), 'attentionVector': e['arms'][key]}
    transition = process.step(input_zone=e['aq']['zone'], encounter=event)
    initial_transition = transition
    decision = [d for d in transition['decisions'] if d['eventId'] == event['eventId']]
    if len(decision) != 1:
        raise ValueError('offered source event was not uniquely recorded')
    recovery = []
    while not decision[0]['applied']:
        if decision[0]['disposition'] != 'DEFER' or len(recovery) >= 40:
            raise ValueError('source event could not be admitted after bounded governed recovery')
        before = process.memory.hysteresis_tension
        process.memory.consolidate_strain()
        after = process.memory.hysteresis_tension
        transition = process.step(input_zone=e['aq']['zone'], encounter=None)
        recovery.append({'memory_tension_before': before, 'memory_tension_after_consolidation': after,
                         'transition': transition})
        decision = [d for d in transition['decisions'] if d['eventId'] == event['eventId']]
        if len(decision) != 1:
            raise ValueError('recovery lost the queued source event')
    if transition['queue_length'] != 0:
        raise ValueError('source queue was not empty after admission')
    return {'event_id': event['eventId'], 'text': text, 'mesh_serial': e['mesh_serial'],
            'transition': transition, 'admitted': bool(decision[0]['applied'] and decision[0]['disposition'] == 'ATTEND'),
            'initial_transition': initial_transition if recovery else None, 'recovery': recovery}


def context(initial_zone, start, kind, switch_groups):
    p = EncounterProcess(current_zone=initial_zone) if kind in ('full', 'no_mesh') else None
    return {'kind': kind, 'process': p, 'position': tuple(start), 'start': tuple(start),
            'history': [], 'traces': [], 'surprise': [], 'filter': ChangePointReader(switch_groups),
            'error_filter': ChangePointReader(switch_groups)}


def base_prior(c, turn, model, beta, noise):
    if c['kind'] == 'history_recent':
        return recent_prior(model, c['history'], beta, noise)
    return c['filter'].prior(turn)


def vector(c):
    if c['kind'] in ('full', 'no_mesh'):
        return num_vector(c['process'], c['traces'], c['surprise'], c['kind'] == 'full')
    return linguistic_vector(c['history'], c['start'], c['position'], c['surprise'])


def goal_prior(c, turn, model, fitted):
    beta, noise = (fitted['beta'], fitted['noise']) if fitted else (2.0, 0.25)
    prior = base_prior(c, turn, model, beta, noise)
    if fitted and c['kind'] in ('full', 'no_mesh', 'linguistic'):
        return model_goals(model, c['position'], prior, vector(c), fitted['arms'][c['kind']])
    return prior


def prediction(model, pos, action, p, beta, noise, explanation):
    probs = distributions(model, pos, action, p, beta, noise)
    goal = NAMES[argmax(p)]
    return {'goal_probabilities': {k: float(v) for k, v in zip(NAMES, p)},
            'response_probabilities': probs,
            'interpretation': explanation % (goal, model.candidates[goal], float(max(p)))}


def predict_context(c, turn, model, fitted):
    beta, noise = (fitted['beta'], fitted['noise']) if fitted else (2.0, 0.25)
    p = goal_prior(c, turn, model, fitted)
    action, alternative, info = select_actions(model, c['position'], p, beta, noise)
    rec = prediction(model, c['position'], action, p, beta, noise,
                     'Given the observed interaction, the current goal hypothesis is %s at %s (%.3f).')
    return action, alternative, info, rec


def update_context(c, turn, model, observation, beta, noise, case_id):
    action, response = observation['intervention'], observation['response']
    if tuple(observation['before']) != c['position']:
        raise ValueError('source position disagrees with public history')
    after_push = model.move(c['position'], action)
    after = model.move(after_push, response)
    if tuple(observation['after_intervention']) != after_push or tuple(observation['after']) != after:
        raise ValueError('source did not execute the reported intervention and response')
    # Error is a feature for every learned reader, not a hidden input to the
    # original P3.16 Mesh dynamics. Fixed parameters prevent fit leakage.
    fixed_prior = c['error_filter'].prior(turn)
    fixed_response = distributions(model, c['position'], action, fixed_prior, 2.0, .25)
    surprise = min(1.0, -math.log(max(fixed_response[response], 1e-9)) / math.log(20))
    q = [likelihood(model, after_push, goal, beta, noise)[response] for goal in NAMES]
    c['filter'].update(turn, q)
    fixed_q = [likelihood(model, after_push, goal, 2.0, .25)[response] for goal in NAMES]
    c['error_filter'].update(turn, fixed_q)
    trace = None
    if c['process'] is not None:
        trace = step_receiver(c['process'], action, response, c['kind'], case_id, turn)
        c['traces'].append(trace)
    c['history'].append(observation)
    c['surprise'].append(surprise)
    c['position'] = after
    return trace, surprise


def local_mesh_probe(process, action, response, case_id, turn):
    clone = copy.deepcopy(process)
    return step_receiver(clone, action, response, 'no_mesh', case_id + '-local', turn)


def attempt(worker, journal, phase, index, fitted):
    case_id = '%s-%05d' % (phase, index)
    seed = (920000000 if phase == 'calibration' else 930000000) + index
    journal.add('attempt', case_id, {'phase': phase, 'maze_seed': seed})
    try:
        active_arms = ('full',) if phase == 'calibration' else ARMS
        init = worker.request({'op': 'init', 'case_id': case_id, 'maze_seed': seed, 'arms': list(active_arms)})
        public = {'case_id': case_id, 'phase': phase, 'maze_seed': seed, 'commitment': init['commitment'],
                  'rows': init['rows'], 'start': init['start'], 'candidates': init['candidates'],
                  'switch_groups': init['switch_groups']}
        journal.add('source_commitment', case_id, public)
        model = MazeModel(public['rows'], public['candidates'])
        initial_zone = START_ZONES[index % len(START_ZONES)]
        contexts = {arm: context(initial_zone, public['start'], arm, public['switch_groups']) for arm in active_arms}
        yoked_nm = context(initial_zone, public['start'], 'no_mesh', public['switch_groups'])
        a0 = state_digest(contexts['full']['process'])
        b0 = state_digest(yoked_nm['process'])
        if a0 != b0:
            raise ValueError('full and no-Mesh matched initial states differ')
        journal.add('matched_initial_state', case_id, {'full_sha256': a0, 'no_mesh_sha256': b0, 'zone': initial_zone})
        frames = []
        beta, noise = (fitted['beta'], fitted['noise']) if fitted else (2.0, .25)
        for turn in range(20):
            active_predictions, actions, info = {}, {}, {}
            for arm, c in contexts.items():
                action, alt, info[arm], active_predictions[arm] = predict_context(c, turn, model, fitted)
                actions[arm] = action
                if arm == 'full':
                    alternative = alt
            full = contexts['full']
            common = full['filter'].prior(turn)
            matched_priors = {'history_full': common,
                             'history_recent': recent_prior(model, full['history'], beta, noise),
                             'intervention_geometry': np.ones(8) / 8}
            vectors = {'full': vector(full), 'no_mesh': vector(yoked_nm),
                       'linguistic': linguistic_vector(full['history'], full['start'], full['position'], full['surprise'])}
            for arm in ('full', 'no_mesh', 'linguistic'):
                matched_priors[arm] = (model_goals(model, full['position'], common, vectors[arm], fitted['arms'][arm])
                                       if fitted else common)
            matched_predictions = {}
            for arm in MATCHED:
                wording = ('Using a uniform goal prior and the current public map and position, the goal hypothesis is %s at %s (%.3f).'
                           if arm == 'intervention_geometry' else
                           'Given the observed interaction, the current goal hypothesis is %s at %s (%.3f).')
                matched_predictions[arm] = prediction(model, full['position'], actions['full'],
                                                       matched_priors[arm], beta, noise, wording)
                if alternative is not None:
                    matched_predictions[arm]['alternative_response_probabilities'] = distributions(
                        model, full['position'], alternative, matched_priors[arm], beta, noise)
            # This screen uses only public geometry and the chosen intervention
            # before source outcome. It is logged at every turn; it never
            # removes a session from the primary intention-to-treat analysis.
            uniform_p = distributions(model, full['position'], actions['full'], np.ones(8) / 8, 4.0, .0)
            screen = {'eligible': max(uniform_p.values()) <= .9, 'max_probability': max(uniform_p.values()),
                      'beta': 4.0, 'noise': .0, 'threshold': .9}
            lock_payload = {'turn': turn, 'actions': actions, 'alternative': alternative,
                            'active_predictions': active_predictions, 'matched_predictions': matched_predictions,
                            'action_information_gain': info, 'matched_vectors': vectors,
                            'full_history_sha256': sha(full['history']), 'public_screen': screen}
            lock = sha(lock_payload)
            journal.add('forecast_lock', case_id, {'sha256': lock, 'payload': lock_payload})
            journal.add('request_intent', case_id, {'turn': turn, 'lock_sha256': lock})
            answer = worker.request({'op': 'step', 'turn': turn, 'lock_sha256': lock,
                                     'actions': actions, 'alternative': alternative})
            journal.add('source_responses', case_id, answer)
            full_obs = answer['responses']['full']
            local = local_mesh_probe(full['process'], full_obs['intervention'], full_obs['response'], case_id, turn)
            traces, surprises = {}, {}
            for arm, c in contexts.items():
                trace, s = update_context(c, turn, model, answer['responses'][arm], beta, noise, case_id)
                traces[arm], surprises[arm] = trace, s
            yoked_trace, _ = update_context(yoked_nm, turn, model, full_obs, beta, noise, case_id + '-yoked')
            full_trace = traces['full']
            active_dest = full_trace['transition']['to_zone']
            mesh_shift = active_dest != local['transition']['to_zone']
            frame = {'turn': turn, 'lock_sha256': lock, 'active_predictions': active_predictions,
                     'matched_predictions': matched_predictions, 'actions': actions, 'alternative': alternative,
                     'responses': answer['responses'], 'matched_vectors': vectors, 'screen': screen,
                     'full_mesh_route_shift': mesh_shift, 'full_surprise': surprises['full'],
                     'full_transition': full_trace, 'local_no_mesh': local, 'yoked_no_mesh': yoked_trace}
            frames.append(frame)
            journal.add('processed', case_id, frame)
        reveal = worker.request({'op': 'reveal'})
        journal.add('source_reveal', case_id, reveal)
        if sha(reveal['private']) != public['commitment'] or reveal['private']['case_id'] != case_id:
            raise ValueError('source commitment mismatch')
        result = {**public, 'frames': frames, 'reveal': reveal}
        journal.add('completed', case_id, {'commitment_verified': True, 'turns': len(frames)})
        return result
    except Exception as exc:
        journal.add('incomplete', case_id, {'reason': type(exc).__name__ + ': ' + str(exc)})
        try:
            worker.request({'op': 'abandon'})
        except Exception:
            raise RuntimeError('source worker unavailable') from exc
        return None


def fit_emission(cases):
    best = None
    for beta in (.5, 1.0, 2.0, 4.0, 8.0):
        for noise in (.05, .15, .3, .5):
            loss = 0.0
            for c in cases:
                model = MazeModel(c['rows'], c['candidates'])
                secret = c['reveal']['private']
                for frame in c['frames']:
                    goal = NAMES[secret['goal_before'] if frame['turn'] < secret['rupture_turn'] else secret['goal_after']]
                    obs = frame['responses']['full']
                    loss -= math.log(max(likelihood(model, tuple(obs['after_intervention']), goal, beta, noise)[obs['response']], 1e-12))
            if best is None or loss < best[0]:
                best = (loss, beta, noise)
    return {'calibration_logloss': best[0], 'beta': best[1], 'noise': best[2]}


def fit(cases):
    out = fit_emission(cases)
    out.update({'classifier': 'standardised L2 logistic regression C=0.3', 'feature_count': 184,
                'source_policy': 'unknown to readers; shared noisy geometric model', 'arms': {}})
    for arm in ('full', 'no_mesh', 'linguistic'):
        xs, ys = [], []
        for c in cases:
            model = MazeModel(c['rows'], c['candidates'])
            filt = ChangePointReader(c['switch_groups'])
            position = tuple(c['start'])
            secret = c['reveal']['private']
            for frame in c['frames']:
                t = frame['turn']
                p = filt.prior(t)
                v = frame['matched_vectors'][arm]
                goal = secret['goal_before'] if t < secret['rupture_turn'] else secret['goal_after']
                for candidate in range(8):
                    xs.append(goal_features(model, position, p, v, candidate))
                    ys.append(int(candidate == goal))
                obs = frame['responses']['full']
                q = [likelihood(model, tuple(obs['after_intervention']), name, out['beta'], out['noise'])[obs['response']]
                     for name in NAMES]
                filt.update(t, q)
                position = tuple(obs['after'])
        scaler = StandardScaler().fit(xs)
        clf = LogisticRegression(C=.3, max_iter=1500, random_state=0).fit(scaler.transform(xs), ys)
        out['arms'][arm] = {'mean': scaler.mean_.tolist(), 'scale': scaler.scale_.tolist(),
                            'coef': clf.coef_[0].tolist(), 'intercept': float(clf.intercept_[0])}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--calibration', type=int, default=48)
    parser.add_argument('--evaluation', type=int, default=80)
    parser.add_argument('--stage', choices=('combined', 'calibration', 'evaluation'), default='combined')
    parser.add_argument('--fitted', help='frozen calibration model for an evaluation shard')
    parser.add_argument('--offset', type=int, default=0, help='first evaluation attempt index for this shard')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.calibration < 2 or args.evaluation < 1 or args.offset < 0:
        raise ValueError('insufficient requested sessions')
    if args.stage == 'evaluation' and not args.fitted:
        raise ValueError('evaluation requires frozen --fitted calibration')
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    journal = Journal(out / 'journal.jsonl')
    files = [*sorted(HERE.glob('*.py')), HERE / 'PLAN.md', ROOT / 'FullNumogram.py',
             ROOT / 'experiments/p316/DynamicNumogram.py', PREVIOUS / 'adapter.py', PREVIOUS / 'encoding.py',
             PREVIOUS / 'third_party/jevon/SOURCE_MANIFEST.json']
    manifest = {'github_sha': os.environ.get('GITHUB_SHA'), 'python': sys.version.split()[0],
                'numpy': np.__version__, 'source_revision': '97f78c9afc6fc949f5714d5ede85c6c66bf911ff',
                'source_model_sha256': '42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f',
                'files': [{'path': str(p.relative_to(ROOT)), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
    (out / 'manifest.json').write_text(canonical(manifest) + '\n')
    journal.add('run_manifest', None, {'sha256': hashlib.sha256((out / 'manifest.json').read_bytes()).hexdigest()})
    worker = Worker()
    try:
        path = out / 'fitted_readers.json'
        if args.stage != 'evaluation':
            calibration = []
            for i in range(args.offset, args.offset + args.calibration * 4):
                case = attempt(worker, journal, 'calibration', i, None)
                if case:
                    calibration.append(case)
                if len(calibration) == args.calibration:
                    break
            if len(calibration) != args.calibration:
                raise RuntimeError('not enough completed calibration sessions')
            fitted = fit(calibration)
            fitted['calibration_complete'] = len(calibration)
            path.write_text(canonical(fitted) + '\n')
        else:
            frozen = Path(args.fitted).read_bytes()
            fitted = json.loads(frozen)
            if fitted.get('calibration_complete', 0) < 2 or set(fitted.get('arms', {})) != {'full', 'no_mesh', 'linguistic'}:
                raise ValueError('invalid frozen calibration')
            path.write_bytes(frozen)
        with path.open('rb') as f:
            os.fsync(f.fileno())
        journal.add('readers_frozen', None, {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                               'calibration_complete': fitted['calibration_complete']})
        if args.stage == 'calibration':
            status = {'status': 'complete', 'calibration_complete': fitted['calibration_complete'],
                      'fitted_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                      'journal_head_sha256': journal.prev}
            (out / 'CALIBRATION_STATUS.json').write_text(json.dumps(status, indent=2, sort_keys=True) + '\n')
            print(json.dumps(status, indent=2, sort_keys=True), flush=True)
            return
        evaluation = []
        for i in range(args.offset, args.offset + args.evaluation * 4):
            case = attempt(worker, journal, 'evaluation', i, fitted)
            if case:
                evaluation.append(case)
            if len(evaluation) == args.evaluation:
                break
        from analysis import analyse
        result = analyse(evaluation)
        events = [json.loads(line) for line in journal.path.read_text().splitlines()]
        result.update({'status': 'complete' if len(evaluation) == args.evaluation else 'incomplete',
                       'calibration_complete': fitted['calibration_complete'], 'evaluation_target': args.evaluation,
                       'attempted_by_phase': dict(collections.Counter(e['data']['phase'] for e in events if e['kind'] == 'attempt')),
                       'incomplete_reasons': dict(collections.Counter(e['data']['reason'] for e in events if e['kind'] == 'incomplete')),
                       'journal_head_sha256': journal.prev,
                       'scope': 'Amelia 0.4 P3.16 research port; known Jevon with engineered stateful wrapper; not tablet or unknown intelligence'})
        (out / 'RESULT.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        print(json.dumps(result, indent=2, sort_keys=True), flush=True)
        if len(evaluation) != args.evaluation:
            raise RuntimeError('not enough completed evaluation sessions')
    finally:
        worker.close()
        journal.close()


if __name__ == '__main__':
    main()
