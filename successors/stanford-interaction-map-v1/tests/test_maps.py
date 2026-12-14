from fractions import Fraction as Q
from types import SimpleNamespace
import unittest

from maps import aggregate, common_offset_count, first_crossing, qualifying_range


class MapTests(unittest.TestCase):
    def test_first_crossing_ignores_later_rebound(self):
        chord = SimpleNamespace(profile=SimpleNamespace(volts=(Q(4), Q(3), Q(7, 2), Q(2)),
                                                       charge=(Q(0), Q(1), Q(2), Q(3))),
                                work=lambda charge: charge)
        scores = first_crossing(chord, [4100, 3500, 3000, 2900, 1900])
        self.assertEqual(scores[4100], ("initial_at_or_below", 0, 0))
        self.assertEqual(scores[3500], ("crossed", Q(1, 2), Q(1, 2)))
        self.assertEqual(scores[3000][1], 1)
        self.assertEqual(scores[2900][1], Q(12, 5))
        self.assertEqual(scores[1900], ("right_censored", None, None))

    def test_shared_offset_count_can_allow_identity_changes(self):
        roles = [{0: "positive", 1: "unresolved", 2: "positive"},
                 {0: "negative", 1: "positive", 2: "negative"}]
        self.assertEqual(common_offset_count(aggregate(roles, range(3)), [1], 1), {1: 1})

    def test_core_stops_at_first_failing_bin(self):
        cert = {9: 3, 10: 2, 11: 4, 12: 4, 13: 4, 14: 0}
        self.assertEqual(qualifying_range(cert, 3, 12), [11, 14])
        self.assertEqual(qualifying_range(cert, 3, 14), [11, 14])
        self.assertIsNone(qualifying_range(cert, 3, 15))
