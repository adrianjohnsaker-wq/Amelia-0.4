"""Tests for make_closed_furnace_wirings.py. Run: python3 -I -m unittest -v test_closed_furnace_wirings"""
import json
import random
import unittest
from pathlib import Path

import make_closed_furnace_wirings as M

HERE = Path(__file__).resolve().parent


class ClosedFurnaceWiringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gates = M.load_numogram()
        cls.base = [e for e, _ in cls.gates]

    def test_numogram_has_29_gates_and_four_loops(self):
        self.assertEqual(len(self.base), 29)
        loops = sorted(e for e in self.base if e[0] == e[1])
        self.assertEqual(loops, [(0, 0), (1, 1), (3, 3), (9, 9)])

    def test_warp_is_closed_in_the_numogram_itself(self):
        exits = [e for e in self.base if e[0] in M.WARP and e[1] not in M.WARP]
        self.assertEqual(exits, [])

    def test_fixed_gates_split(self):
        fixed, free = M.split_fixed_free(self.gates)
        self.assertEqual(len(fixed), 6)
        self.assertEqual(len(free), 23)
        self.assertEqual(sorted(e for e, _ in fixed), sorted([(0, 0), (1, 1), (3, 3), (9, 9), (3, 6), (6, 3)]))

    def test_many_wirings_satisfy_every_constraint(self):
        for seed in range(92000001, 92000001 + 64):
            w = M.closed_furnace_wiring(self.gates, seed, swaps=2000)
            info = M.check_wiring(self.gates, w)
            self.assertEqual(info["warp_exits"], 0, seed)
            self.assertEqual(sorted(info["warp_internal"]), [(3, 3), (3, 6), (6, 3)], seed)

    def test_wiring_is_deterministic_for_a_seed(self):
        a = M.closed_furnace_wiring(self.gates, 92000007, swaps=2000)
        b = M.closed_furnace_wiring(self.gates, 92000007, swaps=2000)
        self.assertEqual(a, b)

    def test_attributes_travel_with_slots(self):
        w = M.closed_furnace_wiring(self.gates, 92000003, swaps=2000)
        self.assertEqual(sorted(json.dumps(a, sort_keys=True) for _, a in w),
                         sorted(json.dumps(a, sort_keys=True) for _, a in self.gates))

    def test_unconstrained_rewire_of_25_gates_does_open_the_warp(self):
        """Control for the control: the same swaps without the Warp constraint open it."""
        rng = random.Random(1)
        nonloop = [list(e) for e in self.base if e[0] != e[1]]
        present = {tuple(e) for e in self.base}
        opened = 0
        trials = 200
        for _ in range(trials):
            slots = [list(e) for e in nonloop]
            pres = set(present)
            for _ in range(2000):
                i, j = rng.randrange(len(slots)), rng.randrange(len(slots))
                if i == j:
                    continue
                (a, b), (c, d) = slots[i], slots[j]
                if a == d or c == b or (a, d) in pres or (c, b) in pres or (a, d) == (c, b):
                    continue
                pres -= {(a, b), (c, d)}
                pres |= {(a, d), (c, b)}
                slots[i], slots[j] = [a, d], [c, b]
            if any(a in M.WARP and b not in M.WARP for a, b in slots):
                opened += 1
        self.assertGreater(opened, trials // 2)

    def test_checker_rejects_a_warp_exit(self):
        bad = [(e, dict(a)) for e, a in self.gates]
        bad[self.base.index((3, 6))] = ((3, 2), bad[self.base.index((3, 6))][1])
        with self.assertRaises(AssertionError):
            M.check_wiring(self.gates, bad)

    def test_checker_rejects_degree_change(self):
        bad = [(e, dict(a)) for e, a in self.gates]
        bad[0] = ((bad[0][0][0], bad[0][0][0]), bad[0][1])  # create a loop, changing degrees
        with self.assertRaises(AssertionError):
            M.check_wiring(self.gates, bad)

    def test_committed_output_matches_generator(self):
        data = json.loads((HERE / "wirings_closed_furnace.json").read_text())
        self.assertEqual(data["summary"]["seeds"], 1024)
        self.assertEqual(len(data["wirings"]), 1024)
        self.assertEqual(data["summary"]["warp_exits_max"], 0)
        for rec in data["wirings"][:16]:
            w = M.closed_furnace_wiring(self.gates, rec["seed"], swaps=2000)
            self.assertEqual(sorted(tuple(e) for e, _ in w), sorted(tuple(e) for e in rec["edges"]))


if __name__ == "__main__":
    unittest.main()
