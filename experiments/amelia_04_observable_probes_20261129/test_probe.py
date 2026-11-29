"""Public geometry and intervention information tests."""
import unittest
from probe_design import observable_board, expected_information
from envs import maze


class ProbeTest(unittest.TestCase):
    def test_public_map_reproducible_and_probe_positions_safe(self):
        a=observable_board(940060000,12)
        self.assertEqual(a,observable_board(940060000,12))
        self.assertEqual(len(a['candidates']),8)
        self.assertIsNone(a['switch_groups'])
        self.assertFalse(a['probe_layout']['geometrically_unseparated_goal_pairs'])
        rows=a['rows'];walls=frozenset((r,c) for r,row in enumerate(rows) for c,v in enumerate(row) if v=='#')
        goals=[tuple(a['candidates']['G%d'%i]) for i in range(8)]
        ds=[maze.bfs_distances(len(rows),walls,g) for g in goals]
        for pos in a['probe_layout']['checkpoints']:
            s=maze.MazeState(len(rows),walls,tuple(pos),goals[0])
            self.assertGreaterEqual(len(s.legal_actions()),2)
            self.assertTrue(all(d[tuple(pos)]>=2 for d in ds))

    def test_information_gain_distinguishes_candidates(self):
        uniform=[1/8]*8
        self.assertAlmostEqual(expected_information(uniform,['north']*8),0)
        self.assertGreater(expected_information(uniform,['north']*4+['south']*4),.69)


if __name__=='__main__':unittest.main(verbosity=2)
