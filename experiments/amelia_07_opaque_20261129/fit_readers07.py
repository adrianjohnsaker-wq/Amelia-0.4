"""Fit equal-capacity readers on separate source simulations; freeze JSON weights."""
import argparse
import json
import random
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from development_adaptive import select
from exact_filter import ExactCyclicObserver
from opaque_source import ACTIONS, EMISSIONS, GOALS, OpaqueCyclicSource
from preflight import digest, train_baseline
from readers07 import ARMS, event_receive, new_context, predict, representation, response_features

HERE = Path(__file__).resolve().parent


def classifier(x, y, classes):
    x = np.asarray(x, dtype=np.float64)
    scaler = StandardScaler().fit(x)
    fit = LogisticRegression(C=.3, max_iter=400, random_state=0).fit(scaler.transform(x), y)
    if tuple(fit.classes_) != tuple(classes):
        raise ValueError('training did not cover every output class')
    return {'mean': scaler.mean_.tolist(), 'scale': scaler.scale_.tolist(),
            'coef': fit.coef_.tolist(), 'intercept': fit.intercept_.tolist()}


def collect(count, table, baseline, fitted=None):
    rng = random.Random(880721)
    rows = {arm: {'goal_x': [], 'goal_y': [], 'response_x': [], 'response_y': []} for arm in ARMS}
    for case in range(count):
        old, new = rng.sample(GOALS, 2)
        rupture = rng.randrange(7, 12)
        seed = rng.randrange(2**48)
        offset = rng.randrange(2)
        source = OpaqueCyclicSource(seed=seed, active_goal=old, jevon_drive=table, emission_offset=offset)
        ideal = ExactCyclicObserver(jevon_drive=table, emission_offsets=(0, 1))
        contexts = {arm: new_context(arm, (1, 2, 4, 5, 7, 8)[case % 6]) for arm in ARMS}
        history = []
        for turn in range(16):
            if turn == rupture: source.set_goal(new)
            goal = old if turn < rupture else new
            action = rng.choice(ACTIONS) if rng.random() < .35 else select(ideal, 0.0)
            for arm, ctx in contexts.items():
                vector = representation(ctx)
                rows[arm]['goal_x'].append(vector)
                rows[arm]['goal_y'].append(goal)
                rows[arm]['response_x'].append(response_features(vector, action, goal))
            emission = source.step(action)
            for arm, ctx in contexts.items():
                rows[arm]['response_y'].append(emission)
                forecast = baseline.predict(history, action) if fitted is None else predict(ctx, action, fitted[arm])[1]
                event_receive(ctx, action, emission, forecast, 'training-%d' % case, turn)
            ideal.observe(action, emission)
            history.append((action, emission))
        if (case + 1) % 100 == 0:
            print('training histories', case + 1, '/', count, flush=True)
    return rows


def fit(rows):
    models = {}
    for arm in ARMS:
        data = rows.pop(arm)
        models[arm] = {'goal': classifier(data['goal_x'], data['goal_y'], GOALS),
                       'response': classifier(data['response_x'], data['response_y'], EMISSIONS)}
        print('fitted', arm, flush=True)
    return models


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True)
    p.add_argument('--sessions', type=int, default=600)
    a = p.parse_args()
    if a.sessions < 20: raise ValueError('insufficient training histories')
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists(): raise FileExistsError(path)
    table = json.loads((HERE / 'jevon_drive_table.json').read_text())['drive_by_goal_and_phase']
    baseline = train_baseline(table)
    first = fit(collect(a.sessions, table, baseline))
    final = fit(collect(a.sessions, table, baseline, first))
    result = {'version': 'stage-0.7', 'training_sessions': a.sessions, 'training_seed': 880721,
              'training_design': '65% model-informed actions and 35% random actions; two-pass self-forecast feedback',
              'goal_labels': list(GOALS), 'emission_labels': list(EMISSIONS),
              'classifier': 'standardized L2 multiclass logistic regression, C=.3',
              'representation_size': 60, 'arms': final}
    result['model_sha256'] = digest(result)
    path.write_text(json.dumps(result, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({'training_sessions': a.sessions, 'arms': list(final),
                      'model_sha256': result['model_sha256']}), flush=True)


if __name__ == '__main__':
    main()
