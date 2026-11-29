import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from subdecadence import deal
from run_ingression import EncounterProcess, make_offer, numogram_field


class ReadingTests(unittest.TestCase):
    def test_deal_is_deterministic_and_obeys_cumulative_rules(self):
        material = {'source': [1, 2, 3], 'prior_numogram_digest': 'a' * 64}
        result = deal(material)
        self.assertEqual(result, deal(material))
        seen, cumulative = set(), 0
        for a in result['aeons']:
            cards = a['set1'] + a['set2']
            for card in cards:
                self.assertNotIn(card['card_id'], seen)
                seen.add(card['card_id'])
            for pair in a['pairs']:
                self.assertEqual(pair['from_zone'] + pair['to_zone'], 9)
                self.assertEqual(pair['score'], abs(pair['from_zone'] - pair['to_zone']))
            self.assertEqual(a['score'], a['pair_total'] - a['unmatched_penalty'])
            cumulative += a['score']
            self.assertEqual(a['cumulative_score'], cumulative)
        self.assertEqual(result['terminal_score'], cumulative)
        self.assertEqual(result['terminal_mesh'], abs(cumulative) if cumulative <= 0 else None)

    def test_source_and_prior_state_both_affect_receipt(self):
        f = {'bands': [.1]*10, 'rms': .2, 'spectral_centroid_hz': 1200.}
        p = EncounterProcess(current_zone=7)
        _, _, a, _, _ = make_offer(f, p, 'test', 0, True)
        changed = dict(f, rms=.3)
        _, _, b, _, _ = make_offer(changed, p, 'test', 0, True)
        other = EncounterProcess(current_zone=8)
        _, _, c, _, _ = make_offer(f, other, 'test', 0, True)
        self.assertNotEqual(a['receipt_sha256'], b['receipt_sha256'])
        self.assertNotEqual(a['receipt_sha256'], c['receipt_sha256'])
        self.assertAlmostEqual(sum(numogram_field(f)), 1.0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
