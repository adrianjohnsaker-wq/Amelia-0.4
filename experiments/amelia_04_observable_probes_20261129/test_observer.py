"""Check exact filtering and the chronology of the interaction."""
import unittest
import numpy as np
from exact_observer import ExactSwitchObserver, next_resistance, infer, NAMES


class KnownRanks:
    def reset(self, public):
        self.public = public
    def ranked(self, position):
        return {g: (['north', 'south'] if int(g[1:]) < 4 else ['south', 'north']) for g in NAMES}


class ObserverTest(unittest.TestCase):
    def setUp(self):
        self.groups = {g: int(i >= 4) for i, g in enumerate(NAMES)}

    def test_uniform_prior_and_known_cross_group_transition(self):
        o = ExactSwitchObserver(self.groups)
        np.testing.assert_allclose(o.prior(0), np.ones(8) / 8)
        choices = {g: 'north' if i < 4 else 'south' for i,g in enumerate(NAMES)}
        o.observe(0, choices, 'north')
        np.testing.assert_allclose(o.prior(1), [0.25]*4 + [0.0]*4)
        np.testing.assert_allclose(o.prior(12), [0.0]*4 + [0.25]*4)

    def test_impossible_observation_fails_rather_than_revealing_goal(self):
        o = ExactSwitchObserver(self.groups)
        with self.assertRaisesRegex(ValueError, 'zero likelihood'):
            o.observe(0, {g: 'north' for g in NAMES}, 'east')

    def test_hysteresis_and_update_after_forecast(self):
        self.assertEqual([next_resistance(0, None, 'east'),next_resistance(0,'east','east'),
                          next_resistance(1,'east','east'),next_resistance(2,'east','west')], [0,1,2,1])
        public = {'switch_groups': self.groups}
        responses = [('east','north'), ('west','north'), ('north','north')]
        frames = [{'responses': {'full': {'intervention':a, 'response':r, 'after_intervention':[1,1]}}} for a,r in responses]
        pred = infer(public, frames, KnownRanks())
        self.assertEqual(pred[0]['hypothesis'], 'G0')
        self.assertAlmostEqual(pred[0]['goal_probabilities']['G0'], .125)
        self.assertAlmostEqual(pred[1]['goal_probabilities']['G0'], .25)
        self.assertEqual(pred[1]['goal_probabilities']['G4'], 0.0)
        self.assertAlmostEqual(sum(pred[0]['response_probabilities'].values()), 1.)


if __name__ == '__main__':
    unittest.main(verbosity=2)
