"""Tests of clone integrity, true response rules and exact-filter correctness."""
import unittest
import numpy as np
from opaque_source import OpaqueCyclicSource,transition,ACTIONS,GOALS,EMISSIONS
from exact_filter import ExactCyclicObserver,vector_transition


class SourceTests(unittest.TestCase):
    def test_explicit_phase_and_clone_remain_exact(self):
        s=OpaqueCyclicSource(seed=0,active_goal='G4',phase=7,prev_phase=2,tension=71)
        self.assertEqual((s.phase,s.prev_phase,s.tension),(7,2,71))
        s.step('PROBE_X');before=s.private_snapshot();branch=s.clone()
        self.assertEqual(before,branch.private_snapshot())
        x=branch.step('PROBE_Z')
        self.assertEqual(before,s.private_snapshot())
        self.assertEqual(x,s.clone().step('PROBE_Z'))

    def test_vectorized_transition_matches_all_scalar_rules(self):
        for goal in GOALS:
            goals=np.full(9,GOALS.index(goal),dtype=int);phases=np.arange(9)
            for tension in (0,20,65,66,100):
                for action in ACTIONS:
                    nxt,em,ten=vector_transition(goals,phases,tension,action)
                    for phase in range(9):
                        s,st,out,_=transition(goal,phase,tension,action)
                        self.assertEqual((int(nxt[phase]),ten,EMISSIONS[int(em[phase])]),(s,st,out))

    def test_hidden_switch_and_phase_remain_in_support(self):
        s=OpaqueCyclicSource(seed=19,active_goal='G2',phase=7)
        filt=ExactCyclicObserver();switch=8
        for t,action in enumerate(ACTIONS*3):
            if t==switch:s.set_goal('G5')
            pred=filt.forecast(action);out=s.step(action)
            self.assertGreater(pred[out],0)
            filt.observe(action,out)
            truth='G2' if t+1<switch else 'G5'
            if t+1!=switch:self.assertGreater(filt.goal_probabilities()[truth],0)
            self.assertAlmostEqual(sum(filt.weights),1.)

    def test_impossible_emission_fails_instead_of_keeping_stale_belief(self):
        f=ExactCyclicObserver()
        # Initial state makes a standard action unable to emit K4.
        with self.assertRaisesRegex(ValueError,'impossible'):
            f.observe('ACT_ALPHA','EMIT_K4')

    def test_optional_jevon_drive_reaches_emissions_and_exact_model(self):
        table=[[((g+2*p)%4) for p in range(9)] for g in range(8)]
        for goal in GOALS:
            gi=GOALS.index(goal)
            for action in ACTIONS:
                s=OpaqueCyclicSource(seed=0,active_goal=goal,phase=7,tension=65,jevon_drive=table)
                emission=s.step(action)
                _,out,_=vector_transition(np.array([gi]),np.array([7]),65,action,table)
                self.assertEqual(emission,EMISSIONS[int(out[0])])
        f=ExactCyclicObserver(jevon_drive=table)
        self.assertAlmostEqual(sum(f.forecast('PROBE_X').values()),1.)

    def test_unknown_token_rotation_is_tracked_not_exposed(self):
        table=[[((g+2*p)%4) for p in range(9)] for g in range(8)]
        source=OpaqueCyclicSource(seed=5,active_goal='G3',phase=4,jevon_drive=table,emission_offset=3)
        f=ExactCyclicObserver(jevon_drive=table,emission_offsets=range(5))
        for action in ('ACT_ALPHA','PROBE_X','ACT_BETA','PROBE_Z'):
            emission=source.step(action);self.assertGreater(f.forecast(action)[emission],0);f.observe(action,emission)
            supported=(f.weights>0)&(f.offset==3)&(f.phase==source.phase)&(f.old==3)
            self.assertTrue(np.any(supported))

if __name__=='__main__':unittest.main(verbosity=2)
