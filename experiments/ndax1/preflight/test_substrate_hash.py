"""Self-tests for the substrate-state encoder. Synthetic, non-registered values only."""

import hashlib
import math
import math
import struct
import unittest

from substrate_hash import (
    REQUIRED_COUNTERS,
    REQUIRED_FLOAT_COUNTERS,
    Composite,
    Target,
    canonical_bytes,
    encode_composite,
    encode_counter,
    encode_target,
    substrate_hash,
)

COUNTERS = {n: i + 1 for i, n in enumerate(REQUIRED_COUNTERS)}
COUNTERS.update({n: 0.25 for n in REQUIRED_FLOAT_COUNTERS})


class Layout(unittest.TestCase):
    def test_composite_is_66_bytes_with_fields_in_order(self):
        c = Composite(id=7, parent_ids=(3, 4), feature=(0.5, -0.0, 1.0, 2.0),
                      creation_step=9, alive=0)
        b = encode_composite(c)
        self.assertEqual(len(b), 66)
        self.assertEqual(b[0], 0x01)
        self.assertEqual(struct.unpack(">Q", b[1:9])[0], 7)
        self.assertEqual(struct.unpack(">QQ", b[9:25]), (3, 4))
        self.assertEqual(struct.unpack(">dddd", b[25:57]), (0.5, -0.0, 1.0, 2.0))
        self.assertEqual(struct.unpack(">Q", b[57:65])[0], 9)
        self.assertEqual(b[65], 0)

    def test_target_is_41_bytes(self):
        b = encode_target(Target(id=2, feature=(1.0, 2.0, 3.0, 4.0)))
        self.assertEqual(len(b), 41)
        self.assertEqual(b[0], 0x02)

    def test_counter_layout(self):
        b = encode_counter("shift_count", 5)
        self.assertEqual(b[0], 0x03)
        self.assertEqual(b[1], len("shift_count"))
        self.assertEqual(b[2:2 + 11], b"shift_count")
        self.assertEqual(struct.unpack(">Q", b[13:21])[0], 5)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            encode_composite(Composite(1, (0, 0), (0.0, 0.0, 0.0, 0.0), 0, 2))
        with self.assertRaises(ValueError):
            encode_composite(Composite(-1, (0, 0), (0.0, 0.0, 0.0, 0.0), 0, 1))
        with self.assertRaises(TypeError):
            encode_target(Target(1, (1, 0.0, 0.0, 0.0)))  # int is not float


class Hashing(unittest.TestCase):
    def setUp(self):
        self.comps = [
            Composite(5, (1, 2), (0.1, 0.2, 0.3, 0.4), 10, 1),
            Composite(2, (0, 1), (0.0, 0.0, 0.0, 0.0), 3, 0),  # dead, retained
        ]
        self.tgts = [Target(9, (1.0, 0.0, 0.0, 0.0)), Target(1, (0.0, 1.0, 0.0, 0.0))]

    def test_order_independent(self):
        h1 = substrate_hash(self.comps, self.tgts, COUNTERS)
        h2 = substrate_hash(list(reversed(self.comps)), list(reversed(self.tgts)),
                            dict(reversed(list(COUNTERS.items()))))
        self.assertEqual(h1, h2)

    def test_dead_composites_are_hashed(self):
        h_with = substrate_hash(self.comps, self.tgts, COUNTERS)
        h_without = substrate_hash(self.comps[:1], self.tgts, COUNTERS)
        self.assertNotEqual(h_with, h_without)

    def test_alive_flag_is_sensitive(self):
        flipped = [Composite(5, (1, 2), (0.1, 0.2, 0.3, 0.4), 10, 0), self.comps[1]]
        self.assertNotEqual(substrate_hash(self.comps, self.tgts, COUNTERS),
                            substrate_hash(flipped, self.tgts, COUNTERS))

    def test_each_counter_is_sensitive(self):
        base = substrate_hash(self.comps, self.tgts, COUNTERS)
        for n in REQUIRED_COUNTERS:
            c = dict(COUNTERS)
            c[n] += 1
            self.assertNotEqual(base, substrate_hash(self.comps, self.tgts, c), n)

    def test_missing_counter_refused(self):
        c = dict(COUNTERS)
        del c["shift_count"]
        with self.assertRaises(ValueError):
            canonical_bytes(self.comps, self.tgts, c)

    def test_duplicate_ids_refused(self):
        with self.assertRaises(ValueError):
            canonical_bytes([self.comps[0], self.comps[0]], [], COUNTERS)

    def test_counter_name_guard_raises_not_truncates(self):
        ok = "a" * 255
        self.assertEqual(encode_counter(ok, 1)[1], 255)
        with self.assertRaises(ValueError):
            encode_counter("a" * 256, 1)
        # multi-byte: 128 * 'é' is 256 UTF-8 bytes
        with self.assertRaises(ValueError):
            encode_counter("é" * 128, 1)

    def test_adjacent_doubles_encode_differently(self):
        adj = math.nextafter(0.1, 2.0)
        self.assertNotEqual(adj, 0.1)
        a = encode_target(Target(1, (0.1, 0.0, 0.0, 0.0)))
        b = encode_target(Target(1, (adj, 0.0, 0.0, 0.0)))
        self.assertNotEqual(a, b)
        self.assertEqual(a, encode_target(Target(1, (0.1, 0.0, 0.0, 0.0))))

    def test_nearby_decimal_double_encodes_differently(self):
        a = encode_target(Target(1, (0.1, 0.0, 0.0, 0.0)))
        b = encode_target(Target(1, (0.1000000000000001, 0.0, 0.0, 0.0)))
        self.assertNotEqual(a, b)

    def test_float_counter_layout_and_tag(self):
        b = encode_counter("U", 0.5)
        self.assertEqual(b[0], 0x04)
        self.assertEqual(b[1], 1)
        self.assertEqual(b[2:3], b"U")
        self.assertEqual(struct.unpack(">d", b[3:11])[0], 0.5)

    def test_float_counter_guards(self):
        with self.assertRaises(TypeError):
            encode_counter("U", 1)          # int is not a float counter value
        with self.assertRaises(ValueError):
            encode_counter("U", float("nan"))
        with self.assertRaises(ValueError):
            encode_counter("U", float("inf"))
        with self.assertRaises(ValueError):
            encode_counter("zone", 0.0)     # float is not a uint64 counter value

    def test_U_is_sensitive_at_adjacent_doubles(self):
        base = substrate_hash(self.comps, self.tgts, COUNTERS)
        for u in (1e-9, math.nextafter(0.25, 1.0)):
            c = dict(COUNTERS); c["U"] = 0.25 + u if u == 1e-9 else u
            self.assertNotEqual(base, substrate_hash(self.comps, self.tgts, c), u)

    def test_zone_is_sensitive(self):
        base = substrate_hash(self.comps, self.tgts, COUNTERS)
        c = dict(COUNTERS); c["zone"] += 1
        self.assertNotEqual(base, substrate_hash(self.comps, self.tgts, c))

    def test_unlisted_counter_refused(self):
        c = dict(COUNTERS); c["derived_ratio"] = 0.5
        with self.assertRaises(ValueError):
            canonical_bytes(self.comps, self.tgts, c)

    def test_known_answer_matches_manual_sha(self):
        expected = hashlib.sha256(
            b"".join(encode_composite(c) for c in sorted(self.comps, key=lambda c: c.id))
            + b"".join(encode_target(t) for t in sorted(self.tgts, key=lambda t: t.id))
            + b"".join(encode_counter(n, COUNTERS[n])
                       for n in sorted(COUNTERS, key=lambda n: n.encode()))
        ).hexdigest()
        self.assertEqual(substrate_hash(self.comps, self.tgts, COUNTERS), expected)


if __name__ == "__main__":
    unittest.main()


class A2Guards(unittest.TestCase):
    def test_nonfinite_feature_refused(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                encode_target(Target(1, (bad, 0.0, 0.0, 0.0)))
            with self.assertRaises(ValueError):
                encode_composite(Composite(1, (0, 0), (0.0, bad, 0.0, 0.0), 0, 1))

    def test_negative_zero_canonicalised(self):
        pos = encode_target(Target(1, (0.0, 0.5, 0.5, 0.5)))
        neg = encode_target(Target(1, (-0.0, 0.5, 0.5, 0.5)))
        self.assertEqual(pos, neg)
        self.assertEqual(encode_counter("U", 0.0), encode_counter("U", -0.0))

    def test_valid_values_unchanged_by_a2(self):
        # A2 must not change bytes for non-(-0.0) finite values.
        self.assertEqual(encode_target(Target(1, (0.1, 0.2, 0.3, 0.4))),
                         b"\x02" + struct.pack(">Q", 1) + struct.pack(">dddd", 0.1, 0.2, 0.3, 0.4))

