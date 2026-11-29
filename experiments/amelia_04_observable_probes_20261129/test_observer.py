"""Check exact filtering and the chronology of the interaction."""
import unittest
import numpy as np
from exact_observer import ExactSwitchObserver, next_resistance, infer, score, NAMES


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

    def test_last_recorded_response_enters_nine_turn_observability(self):
        class FinalDiscriminator(KnownRanks):
            def ranked(self, position):
                if position[0] == 19:
                    return {g: (['north','south'] if g in ('G0','G4') else ['south','north']) for g in NAMES}
                return {g: ['north','south'] for g in NAMES}
        public={'switch_groups': self.groups}
        frames=[{'responses': {'full': {'intervention':('east' if i % 2 else 'west'),
                'response':'north', 'after_intervention':[i,0]}}} for i in range(20)]
        records=infer(public,frames,FinalDiscriminator())
        self.assertEqual(sum(x > 1e-12 for x in records[-1]['goal_probabilities'].values()), 8)
        case={'public':public, 'reveal': {'private': {'case_id':'test','rupture_turn':11,
              'goal_before':0,'goal_after':4}, 'wrapper_trace': {'full': [{'resistance':0} for _ in range(20)]}}}
        result=score(case,records)
        self.assertEqual(result['remaining_goals_at_post_window'], 2)
        self.assertEqual(result['source_replay_mismatch_turns'], [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
