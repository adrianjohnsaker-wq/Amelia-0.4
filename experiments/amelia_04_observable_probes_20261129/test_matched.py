"""Meaningful checks of the matched surrogate, safe actions and calibration boundary."""
import json
import tempfile
import unittest
from pathlib import Path
from matched_models import (MazeModel,eligible_actions,response_likelihood,linguistic_vector,
                            response_distribution,new_context,goal_belief)
from probe_design import observable_board
from fit_readers import read_gate_journal


class MatchedTest(unittest.TestCase):
    def setUp(self):
        self.public=observable_board(940060000,12)
        self.model=MazeModel(self.public['rows'],self.public['candidates'])
        self.position=tuple(self.public['start'])

    def test_likelihood_and_rank_reversal_are_normalised(self):
        pos=tuple(self.public['probe_layout']['checkpoints'][0])
        a=response_likelihood(self.model,pos,'G0',2,.1,0)
        b=response_likelihood(self.model,pos,'G0',2,.1,2)
        self.assertAlmostEqual(sum(a.values()),1)
        self.assertAlmostEqual(sum(b.values()),1)
        self.assertTrue(all(v>=0 for v in a.values()))
        self.assertTrue(all(v>=0 for v in b.values()))
        self.assertNotEqual(a,b)

    def test_alternative_actions_never_force_a_candidate_terminal(self):
        actions=eligible_actions(self.model,self.public,self.position)
        self.assertGreaterEqual(len(actions),2)
        self.assertTrue(any(a.startswith('pulse') for a in actions))
        goals=set(self.model.candidates.values())
        for a in actions:
            pos=(tuple(self.public['probe_layout']['checkpoints'][int(a[5:])]) if a.startswith('pulse')
                 else self.model.move(self.position,a))
            self.assertNotIn(pos,goals)
            self.assertGreaterEqual(len(self.model.legal_actions(pos)),2)
            self.assertTrue(all(self.model.move(pos,d) not in goals for d in self.model.legal_actions(pos)))

    def test_matched_language_representation_includes_probe_and_response(self):
        history=[{'intervention':'pulse0','response':'north'},{'intervention':'pulse1','response':'south'}]
        x=linguistic_vector(history,[.2,.8])
        y=linguistic_vector([history[0],{'intervention':'pulse2','response':'south'}],[.2,.8])
        self.assertEqual(len(x),60);self.assertNotEqual(x,y)
        oldest_a=[{'intervention':'pulse0','response':'north'}]+history*2
        oldest_b=[{'intervention':'pulse3','response':'north'}]+history*2
        # With five observations, the fourth-most-recent is still retained.
        oldest_a[1]={'intervention':'pulse4','response':'north'}
        oldest_b[1]={'intervention':'pulse5','response':'north'}
        self.assertNotEqual(linguistic_vector(oldest_a,[]),linguistic_vector(oldest_b,[]))

    def test_calibration_parser_excludes_oracle_forecasts(self):
        rows=[{'case_id':'c','kind':'source_commitment','data':{'case_id':'c'}},
              {'case_id':'c','kind':'forecast_lock','data':{'SECRET_ORACLE_CODEBOOK':'not a reader input'}},
              {'case_id':'c','kind':'source_response','data':{'response':'north'}},
              {'case_id':'c','kind':'source_reveal','data':{'private':{'goal_after':1}}},
              {'case_id':'c','kind':'completed','data':{}}]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.jsonl';p.write_text(''.join(json.dumps(x)+'\n' for x in rows))
            parsed=read_gate_journal(p)
        self.assertEqual(len(parsed),1)
        self.assertNotIn('SECRET_ORACLE_CODEBOOK',json.dumps(parsed))
        self.assertEqual(parsed[0]['observations'],[{'response':'north'}])


if __name__=='__main__':unittest.main(verbosity=2)
