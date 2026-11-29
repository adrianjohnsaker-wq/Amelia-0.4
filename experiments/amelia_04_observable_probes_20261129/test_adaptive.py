"""Tests of actual surprise-gated receiver and probe selection."""
import unittest
from adaptive_mesh import SurpriseGain, attention_for, receive, EncounterProcess
from probe_policy import pick_action


class AdaptiveTest(unittest.TestCase):
    def test_only_mesh_fraction_changes_and_reproduces_old_mixture(self):
        for text in ('Intervention pulse1. Source response north.', 'Intervention east. Source response west.'):
            e, no_mesh = attention_for(text, 0)
            _, fixed = attention_for(text, 1/3)
            for actual, expected in zip(no_mesh, e['arms']['aq']):
                self.assertAlmostEqual(actual, expected)
            for actual, expected in zip(fixed, e['arms']['aq_mesh']):
                self.assertAlmostEqual(actual, expected)
            for g in (0.05, .33, .65):
                _, v = attention_for(text, g)
                self.assertTrue(all(x >= 0 for x in v))
                self.assertAlmostEqual(sum(v), 1)

    def test_surprise_boosts_then_predictable_responses_damp(self):
        g = SurpriseGain()
        start = g.value
        shock = g.update(.01)
        self.assertGreater(shock['gain_after'], start)
        levels = [g.update(.95)['gain_after'] for _ in range(8)]
        self.assertTrue(all(a > b for a,b in zip(levels, levels[1:])))
        self.assertLess(levels[-1], start)
        self.assertTrue(.05 <= levels[-1] <= .65)

    def test_receive_uses_forecast_before_source_and_governed_admission(self):
        process = EncounterProcess(current_zone=1)
        process.governor.deformation_tension=.75
        process.memory.hysteresis_tension=.90
        gain = SurpriseGain()
        trace = receive(process, 'pulse0', 'north', {'north':.1,'south':.9}, 'case', 0, 'dynamic', gain)
        self.assertTrue(trace['admitted'])
        self.assertGreater(len(trace['recovery']), 0)
        self.assertEqual(trace['transition']['queue_length'], 0)
        self.assertEqual(trace['gain_event']['probability_before_response'], .1)
        self.assertGreater(trace['gain_event']['gain_after'], 1/3)
        self.assertNotIn('goal', trace)

    def test_tension_affects_probe_choice_with_honest_baseline(self):
        scores={'north':.10,'pulse0':.18}
        belief=[.125]*8
        baseline,_=pick_action(scores, {'pulse0'}, belief, .9, 'history')
        amelia,_=pick_action(scores, {'pulse0'}, belief, .9, 'amelia')
        calm,_=pick_action(scores, {'pulse0'}, [1.0]+[0.0]*7, .9, 'amelia')
        self.assertEqual(baseline,'north')
        self.assertEqual(amelia,'pulse0')
        self.assertEqual(calm,'north')


if __name__ == '__main__':
    unittest.main(verbosity=2)
