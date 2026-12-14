from fractions import Fraction as Q
import unittest

from compare import affine_minimum, best_shift, compare, excursion, interpolate
from audit_transfer import beat_interval, verify_comparison


def knot(q, v, step, late=None):
    return {"q_mAh": Q(q), "v30_mV": Q(v), "v180_mV": Q(v if late is None else late),
            "pulse_charge_mAh": Q(q), "pulse_step": step}


class CompareTests(unittest.TestCase):
    def test_exact_interior_minimax_and_strict_exclusion(self):
        a, b = [Q(0), Q(1)], [Q(1), Q(0)]
        h, t = affine_minimum(a, b)
        self.assertEqual((h, t), (Q(1, 2), Q(1, 2)))
        self.assertFalse(beat_interval(a, b, h))
        self.assertTrue(beat_interval(a, b, h + Q(1, 100)))

    def test_closed_endpoint_and_constant_limits(self):
        self.assertEqual(affine_minimum([Q(2)], [Q(4)]), (2, 0))
        self.assertEqual(affine_minimum([Q(4)], [Q(2)]), (2, 1))
        self.assertFalse(beat_interval([Q(4)], [Q(4)], Q(4)))

    def test_separate_components_and_point_outside_support(self):
        long = [knot(1, 6, 2, 4), knot(3, 4, 3, 2)]
        one = excursion(knot(2, 8, 1), long, Q(0))
        self.assertEqual([one[k] for k in ("campaign_mV", "long_rest_mV", "combined_mV")], [3, 2, 5])
        with self.assertRaisesRegex(ValueError, "interpolation support"):
            interpolate(long, Q(0), "v30_mV")

    def test_knot_crossing_and_literal_global_check(self):
        short = [knot(2, 2, 5), knot(3, 2, 7)]
        long = [knot(1, 0, 4), knot(2, 1, 6), knot(3, 4, 8), knot(4, 0, 10)]
        result = compare(short, long, Q(1))
        self.assertEqual(verify_comparison(short, long, Q(1), result)[:2], (2, 2))
        self.assertEqual(best_shift(short, long, Q(1)), (Q(2, 7), Q(3, 7)))
