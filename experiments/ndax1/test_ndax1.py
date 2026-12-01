#!/usr/bin/env python3
"""Unit and invariant tests for NDAX-1 Stage 1. Run: python3 -m unittest -v test_ndax1"""
import math
import random
import unittest
from collections import Counter

import ndax1 as m


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.true = m.build_core("true", 1)
        self.shuf = m.build_core("shuffled", 1)
        self.abl = m.build_core("ablated", 1)

    def test_rewire_preserves_out_strength_and_degrees(self):
        base = [(int(g["source"]), int(g["target"]), float(m.gate_strength(g)))
                for g in m.FULL_NUMOGRAM_GATES]
        new, info = m.rewire(base, random.Random(5))
        self.assertGreater(info["swaps_done"], 0)
        for z in range(m.N_ZONES):
            old_out = sum(w for s, t, w in base if s == z)
            new_out = sum(w for s, t, w in new if s == z)
            self.assertAlmostEqual(old_out, new_out, places=12)
            self.assertEqual(sum(1 for s, _, _ in base if s == z),
                             sum(1 for s, _, _ in new if s == z))
            self.assertEqual(sum(1 for _, t, _ in base if t == z),
                             sum(1 for _, t, _ in new if t == z))
        self.assertEqual(sorted(w for _, _, w in base), sorted(w for _, _, w in new))
        self.assertFalse(any(s == t for s, t, _ in new))
        self.assertEqual(len({(s, t) for s, t, _ in new}), len(new))

    def test_shuffled_changes_routing_targets(self):
        true_edges = {(s, t) for s in self.true["out"] for t, _ in self.true["out"][s]}
        shuf_edges = {(s, t) for s in self.shuf["out"] for t, _ in self.shuf["out"][s]}
        self.assertNotEqual(true_edges, shuf_edges)

    def test_N_table_matched_between_true_and_shuffled(self):
        for z in range(m.N_ZONES):
            self.assertAlmostEqual(self.true["N"][z], self.shuf["N"][z], places=12)
        self.assertTrue(all(0.0 <= v <= 1.0 for v in self.true["N"].values()))
        self.assertTrue(all(abs(v - 0.5) < 1e-12 for v in self.abl["N"].values()))

    def test_every_zone_has_outgoing_gate(self):
        for z in range(m.N_ZONES):
            self.assertTrue(self.true["out"][z])
            self.assertTrue(self.shuf["out"][z])


class DynamicsTests(unittest.TestCase):
    def test_features_and_probabilities_bounded(self):
        w = m.World(3, m.build_core("true", 3))
        ar = random.Random(1)
        cr = random.Random(2)
        for t in range(3000):
            w.step(t, ar, cr, w.targets, "active", 2.0, 1.0)
        for f in w.efeat:
            self.assertTrue(all(0.0 <= x < 1.0 for x in f))
        self.assertTrue(0.0 <= w.sum_d / w.attempts <= 1.0)
        self.assertTrue(0.0 < w.sum_p / w.attempts < 1.0)

    def test_routing_follows_current_zone_out_edges(self):
        core = m.build_core("true", 4)
        w = m.World(4, core)
        ar = random.Random(1)
        cr = random.Random(2)
        for t in range(2000):
            before = w.zone
            acc_before = w.accepts
            w.step(t, ar, cr, w.targets, "active", 2.0, 1.0)
            if w.accepts > acc_before:
                allowed = {tt for tt, _ in core["out"][before]}
                self.assertIn(w.zone, allowed)

    def test_ablated_core_never_routes(self):
        w = m.World(4, m.build_core("ablated", 4))
        ar = random.Random(1)
        cr = random.Random(2)
        for t in range(1000):
            w.step(t, ar, cr, w.targets, "active", 2.0, 1.0)
        self.assertEqual(w.zone, 0)
        self.assertEqual(w.events, 0)


class InvariantTests(unittest.TestCase):
    """Core-independence control: non-active controllers must not depend on the core."""

    FIELDS = ["attempts", "accepts", "created", "novel", "viable_novel", "ia_count",
              "archive_size", "trained_unseen_hits", "fresh_unseen_hits", "transfer_gain",
              "train_targets_hit", "mean_p"]

    def test_non_active_controllers_identical_across_cores(self):
        for controller in ("off", "deficit", "random"):
            rows = {}
            for core in m.CORES:
                rows[core] = m.run_one((7, (controller, 0.0, m.THETA, core)))
            for field in self.FIELDS:
                vals = {rows[c][field] for c in m.CORES}
                self.assertEqual(len(vals), 1, "%s differs across cores on %s: %s"
                                 % (controller, field, vals))

    def test_composition_does_not_saturate(self):
        # Stage 1b: composites must stay diverse (Stage 1 saturated to 127 features / 12452).
        r = m.run_one((11, ("active", 2.0, m.THETA, "true")))
        self.assertGreater(r["distinct_feature_frac"], 0.5)

    def test_run_is_deterministic(self):
        job = (9, ("active", 2.0, m.THETA, "true"))
        self.assertEqual(m.run_one(job), m.run_one(job))

    def test_active_controller_depends_on_core(self):
        a = m.run_one((7, ("active", 2.0, m.THETA, "true")))
        b = m.run_one((7, ("active", 2.0, m.THETA, "ablated")))
        self.assertNotEqual(a["mean_N"], b["mean_N"])


if __name__ == "__main__":
    unittest.main()
