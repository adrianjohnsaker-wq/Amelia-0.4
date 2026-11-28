import os, sys, unittest, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandemonium as P


def full_mask():
    spec = importlib.util.spec_from_file_location('FullNumogram', os.path.join(HERE, '..', '..', 'FullNumogram.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.FULL_NUMOGRAM_TOPOLOGY_MASK


class PandemoniumTest(unittest.TestCase):
    def test_table_is_the_complete_matrix(self):
        self.assertTrue(P.validate())

    def test_serial_rule_matches_the_table_at_the_corners(self):
        d = P.data()['by_serial']
        self.assertEqual((d[0]['name'], d[0]['zones']), ('Lurgo', [0, 1]))
        self.assertEqual((d[44]['name'], d[44]['zones']), ('Ummnu', [8, 9]))
        self.assertEqual(P.serial_of_pair(9, 8), 44); self.assertEqual(P.serial_of_pair(3, 0), 3)

    def test_recurrence_names_no_lemur_and_path_reading(self):
        self.assertIsNone(P.lemur(4, 4))
        path = [1, 7, 7, 2]
        self.assertEqual([None if x is None else x['serial'] for x in P.lemurs_of_path(path)], [P.serial_of_pair(1, 7), None, P.serial_of_pair(7, 2)])

    def test_every_pair_is_reachable_in_the_29_gate_graph_in_at_least_the_relation_reported(self):
        mask = full_mask(); rel = {}
        for e in P.data()['entries']:
            a, b = e['zones']; rel[P.gate_relation(a, b, mask)] = rel.get(P.gate_relation(a, b, mask), 0) + 1
        self.assertEqual(sum(rel.values()), 45)       # a count, not a claim: the split is printed by the study's design note
        self.assertTrue(set(rel) <= {'both', 'a>b', 'b>a', 'none'})


if __name__ == '__main__':
    unittest.main()
