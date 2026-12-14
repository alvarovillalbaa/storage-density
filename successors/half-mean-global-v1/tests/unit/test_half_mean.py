"""Exact controls for the threshold and paired residence argument."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from audit import factored_curvature_difference, threshold_fields
from study import classify, curvature
import record


class HalfMeanTests(unittest.TestCase):
    def test_equality_is_uniquely_uniform(self):
        row = classify(3, [2, 3])
        self.assertEqual((row['status'], row['orientations'], row['minimum_relative_to_uniform_upper']),
                         (record.UNIFORM, 1, 0))

    def test_convex_bulk_is_uniform(self):
        self.assertEqual(classify(2, ['1/1000']*2)['status'], record.UNIFORM)

    def test_below_old_projection_gate(self):
        self.assertEqual(classify(3, ['1/20', '1/10'])['orientations'], 2)

    def test_no_threshold_rounding(self):
        gap = Q(1, 10**60)
        row = classify(3, [2-2*gap, 2-gap])
        self.assertEqual(row['trial_squared_amplitude'], gap/16)
        self.assertEqual(row['minimum_relative_to_uniform_upper'], -gap**2/128)

    def test_whole_interval_refuses_threshold_straddle(self):
        with self.assertRaisesRegex(ValueError, 'straddles'):
            classify(3, [1, 2])
        with self.assertRaisesRegex(ValueError, 'straddle'):
            threshold_fields(3, 1, 2)

    def test_nonpositive_or_reversed_stiffness_refused(self):
        for pair in [(0, 1), (2, 1), (-1, -1)]:
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                classify(3, pair)

    def test_factored_curvature_matches_derivatives_across_center(self):
        for m in [Q(-2, 9), Q(-1, 10), Q(0), Q(1, 10), Q(2, 9)]:
            for x in [Q(0), Q(1, 20), Q(1, 4)]:
                with self.subTest(midpoint=m, offset=x):
                    d = factored_curvature_difference(m, x)
                    self.assertEqual(d, curvature(m+x, 4)-curvature(m-x, 4))
                    self.assertEqual((d > 0)-(d < 0), (m*x > 0)-(m*x < 0))

    def test_turning_pair_excludes_log_endpoints(self):
        for m, x in [(0, Q(1, 2)), (Q(1, 4), Q(1, 4)), (0, -1)]:
            with self.subTest(midpoint=m, offset=x), self.assertRaises(ValueError):
                factored_curvature_difference(m, x)

    def test_quartic_secant_difference_cancels_quadratic_tilt(self):
        for m in [Q(-1, 9), Q(0), Q(1, 9)]:
            a, x = Q(1, 3), Q(1, 5)
            def bulk(t):
                return t**4-7*t*t+4*t+1
            chord = (bulk(m+a)-bulk(m-a))/(2*a)
            self.assertEqual(bulk(m+x)-bulk(m-x)-2*x*chord, -8*m*x*(a*a-x*x))

    def test_two_arithmetic_paths_agree_on_discrete_boundaries(self):
        cards = [(3, [2, 3]), (0, ['1/16']*2), ('201/100', ['1/500', '1/250']), (6, [1, 3])]
        for w, b in cards:
            with self.subTest(w=w, b=b):
                self.assertEqual(record.encoded(classify(w, b)), record.encoded(threshold_fields(w, *b)))


if __name__ == '__main__':
    unittest.main()
