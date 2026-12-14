from fractions import Fraction as Q
import unittest

from audit_charge import below_width
from offsets import Observation, forbidden, least_span, open_union, required_rate, slope_witness


class ChargeOffsetTests(unittest.TestCase):
    def test_touching_open_intervals_preserve_the_allowed_boundary(self):
        self.assertEqual(open_union([(-1, 0), (0, 1)]), [(-1, 0), (0, 1)])
        self.assertEqual(least_span([(0, 1, -1, 0), (0, 1, 0, 1)], 2)["span_mAh"], 0)

    def test_three_file_span_and_strict_audit(self):
        rows = [Observation(i, 1, (Q(0), Q(0)), (Q(i), Q(i))) for i in range(3)]
        cuts = forbidden(rows, Q(1))
        result = least_span(cuts, 3)
        self.assertEqual(result["span_mAh"], 2)
        self.assertEqual(slope_witness(rows, result["initial_offsets_mAh"], Q(1)), [0, 1, 2])
        self.assertFalse(below_width(cuts, 3, Q(2))[0])
        self.assertTrue(below_width(cuts, 3, Q(3))[0])
        self.assertIsNone(required_rate(rows))

    def test_uncertain_charge_can_weaken_the_span_bound(self):
        rows = [Observation(0, 1, (Q(0), Q(2)), (Q(0), Q(0))),
                Observation(1, 1, (Q(0), Q(2)), (Q(1), Q(1)))]
        self.assertEqual(least_span(forbidden(rows, Q(1)), 2)["span_mAh"], 1)
        self.assertEqual(least_span(forbidden(rows, Q(1), uncertain=True), 2)["span_mAh"], 0)

    def test_multiple_ordinal_rows_share_one_offset_per_file(self):
        rows = [Observation(0, 1, (Q(0), Q(0)), (Q(0), Q(0))),
                Observation(0, 2, (Q(2), Q(2)), (Q(0), Q(0))),
                Observation(1, 1, (Q(0), Q(0)), (Q(1), Q(1)))]
        self.assertEqual(least_span(forbidden(rows, Q(2)), 2)["span_mAh"], Q(1, 2))
