import copy
import unittest

from opaque_source import EMISSIONS, EMISSION_ZONES
from readers07 import ARMS, event_receive, new_context, representation, response_features


class ReaderTests(unittest.TestCase):
    def test_equal_representation_size_and_prime_zone_admission(self):
        distribution = {e: .2 for e in EMISSIONS}
        for arm in ARMS:
            ctx = new_context(arm, 1)
            self.assertEqual(len(representation(ctx)), 60)
            trace = event_receive(ctx, 'ACT_ALPHA', 'EMIT_K2', distribution, 'case', 0)
            self.assertEqual(len(representation(ctx)), 60)
            if arm in ('dynamic', 'fixed', 'no_mesh'):
                self.assertTrue(trace['admitted'])
                self.assertEqual(trace['input_zone'], EMISSION_ZONES['EMIT_K2'])
        self.assertEqual(len(response_features([0] * 60, 'PROBE_X', 'G1')), 482)

    def test_surprise_changes_gain_and_cloned_receiver_does_not_change_origin(self):
        initial = new_context('dynamic')
        high, low = copy.deepcopy(initial), copy.deepcopy(initial)
        surprising = {'EMIT_K0': .04, 'EMIT_K1': .24, 'EMIT_K2': .24, 'EMIT_K3': .24, 'EMIT_K4': .24}
        expected = {'EMIT_K0': .84, 'EMIT_K1': .04, 'EMIT_K2': .04, 'EMIT_K3': .04, 'EMIT_K4': .04}
        a = event_receive(high, 'PROBE_X', 'EMIT_K0', surprising, 'high', 0)
        b = event_receive(low, 'PROBE_X', 'EMIT_K0', expected, 'low', 0)
        self.assertGreater(a['gain_event']['gain_after'], b['gain_event']['gain_after'])
        self.assertEqual(initial['history'], [])
        self.assertEqual(initial['process'].step_count, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
