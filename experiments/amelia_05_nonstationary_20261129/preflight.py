"""Engineering checks only; no observation here enters the study."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'jevon_interface_20261129'
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(PREVIOUS), str(ROOT), str(PREVIOUS / 'third_party/jevon')]
from envs import maze
from encoding import encode
from adapter import EncounterProcess
sys.path.insert(0, str(HERE))  # the inherited adapter prepends the P3.16 folder
from readers import ChangePointReader, MazeModel, NAMES, eligible_actions
from run import Worker, step_receiver
from source_worker import construct_board, resistance_next, select_source_response


class Preflight(unittest.TestCase):
    def test_source_and_research_port_files(self):
        dynamic = (ROOT / 'experiments/p316/DynamicNumogram.py').read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(dynamic)).encode() + b'\0' + dynamic).hexdigest()
        self.assertEqual(blob, 'b7fbf5ff1492c83271bd278aa5c79a8fd896f28c')
        source = PREVIOUS / 'third_party/jevon'
        manifest = json.loads((source / 'SOURCE_MANIFEST.json').read_text())
        self.assertEqual(len(manifest['files']), 15)
        for item in manifest['files']:
            self.assertEqual(hashlib.sha256((source / item['path']).read_bytes()).hexdigest(), item['packaged_sha256'])

    def test_public_goal_groups_and_distance_guard(self):
        state, start, goals, groups = construct_board(910000001)
        d = maze.bfs_distances(state.size, state.walls, start)
        self.assertTrue(all(d[g] >= 41 for g in goals))
        self.assertEqual(sorted(groups.values()), [0, 0, 0, 0, 1, 1, 1, 1])
        self.assertEqual(len(set(goals)), 8)

    def test_change_point_reader_respects_known_switch_family(self):
        groups = {name: int(i >= 4) for i, name in enumerate(NAMES)}
        model = ChangePointReader(groups)
        model.weights[:] = 0
        model.weights[0, 0, 4] = 1
        self.assertEqual(int(np.argmax(model.prior(6))), 0)
        self.assertEqual(int(np.argmax(model.prior(7))), 4)

    def test_wrapper_really_has_hysteresis(self):
        r, previous = 0, None
        for action in ('north', 'north', 'north'):
            r = resistance_next(r, previous, action)
            previous = action
        self.assertEqual(r, 2)
        ranking, chosen = select_source_response({'north': .8, 'east': .2}, r)
        self.assertEqual((ranking[0], chosen), ('north', 'east'))
        r = resistance_next(r, previous, 'east')
        self.assertEqual(r, 1)
        _, chosen = select_source_response({'north': .8, 'east': .2}, r)
        self.assertEqual(chosen, 'north')

    def test_no_mesh_ablation_uses_the_same_aq_input(self):
        full = EncounterProcess(current_zone=1)
        no_mesh = copy.deepcopy(full)
        action, response = 'south', 'west'
        e = encode('Intervention south. Source response west.')
        a = step_receiver(full, action, response, 'full', 'test', 0)
        b = step_receiver(no_mesh, action, response, 'no_mesh', 'test', 0)
        da = next(x for x in a['transition']['decisions'] if x['eventId'] == a['event_id'])
        db = next(x for x in b['transition']['decisions'] if x['eventId'] == b['event_id'])
        self.assertEqual(da['attentionVector'], e['arms']['aq_mesh'])
        self.assertEqual(db['attentionVector'], e['arms']['aq'])

    def test_governed_recovery_admits_a_deferred_source_event(self):
        process = EncounterProcess(current_zone=1)
        process.governor.deformation_tension = .75
        process.memory.hysteresis_tension = .90
        trace = step_receiver(process, 'north', 'south', 'full', 'recovery-test', 0)
        self.assertGreater(len(trace['recovery']), 0)
        self.assertTrue(trace['admitted'])
        self.assertEqual(trace['transition']['queue_length'], 0)
        self.assertEqual(trace['initial_transition']['decisions'][0]['disposition'], 'DEFER')
        self.assertTrue(any(d['applied'] and d['eventId'] == trace['event_id'] for d in trace['transition']['decisions']))

    def test_source_hides_regime_and_requires_a_lock(self):
        worker = Worker()
        try:
            public = worker.request({'op': 'init', 'case_id': 'preflight', 'maze_seed': 910000002, 'arms': ['full']})
            self.assertNotIn('goal_before', public)
            self.assertNotIn('goal_after', public)
            self.assertNotIn('rupture_turn', public)
            with self.assertRaises(RuntimeError):
                worker.request({'op': 'reveal'})
            model = MazeModel(public['rows'], public['candidates'])
            actions = eligible_actions(model, tuple(public['start']))
            self.assertGreaterEqual(len(actions), 2)
            with self.assertRaises(RuntimeError):
                worker.request({'op': 'step', 'turn': 0, 'lock_sha256': 'bad', 'actions': {'full': actions[0]}})
            got = worker.request({'op': 'step', 'turn': 0, 'lock_sha256': 'a' * 64,
                                  'actions': {'full': actions[0]}, 'alternative': actions[1]})
            self.assertEqual(got['responses']['full']['status'], 'model_choice_with_hysteretic_wrapper')
            self.assertNotIn('resistance', got['responses']['full'])
            self.assertNotIn('model_probabilities', got['responses']['full'])
        finally:
            worker.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
