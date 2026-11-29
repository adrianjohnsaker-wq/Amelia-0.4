import sys
import unittest
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import acoustic_bridge as bridge
import subdecadence
from reader import Reader


class BridgeTests(unittest.TestCase):
    def test_scoring_matches_preserved_implementation(self):
        for i in range(100):
            material={'fixture':i}
            deck,_ = subdecadence.shuffled_deck(material)
            expected = subdecadence.deal(material)
            actual = bridge.score_deck(deck)
            for key in ('aeons','terminal_score','terminal_mesh','terminal_entity','result_state'):
                self.assertEqual(actual[key],expected[key])

    def test_source_deck_is_complete_and_deterministic(self):
        v=[.1,.3,.4,.7,.9]
        deck,meta=bridge.structured_deck(v,[.3,.2,.5,.7,.8])
        self.assertEqual(len(deck),40)
        self.assertEqual(len({x['card_id'] for x in deck}),40)
        self.assertEqual((deck,meta),bridge.structured_deck(v,[.3,.2,.5,.7,.8]))

    def test_all_complement_first_hand_has_constant_score(self):
        # When every syzygy is paired with its complement, order cannot
        # create information in the sum: 9 + 7 + 5 + 3 + 1 = 25.
        for v in ([.1]*5,[.9]*5,[.2,.3,.4,.7,.9]):
            deck,_=bridge.structured_deck(v,v)
            self.assertEqual(bridge.score_deck(deck)['aeons'][0]['score'],25)

    def test_quantization_rejects_invalid_values(self):
        with self.assertRaises(ValueError): bridge.structured_deck([1,2,3])
        with self.assertRaises(ValueError): bridge.structured_deck([np.nan]*5)

    def test_theta12_release_is_a_recorded_temporary_gate(self):
        r=Reader()
        r.process.current_zone=3
        r.warp_run=12
        r.last_nonwarp_target=7
        before=len(r.process.gates)
        t=r._one(None,None)
        self.assertTrue(t['experimental_release'])
        self.assertEqual(t['from_zone'],3)
        self.assertEqual(t['to_zone'],7)
        self.assertEqual(len(r.process.gates),before)


if __name__=='__main__': unittest.main()
