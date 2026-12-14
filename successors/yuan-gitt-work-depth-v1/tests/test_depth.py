import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from depth import UNIT, Profile, depth_knots, oriented, positive_length, scan_values


class WorkDepthTest(unittest.TestCase):
    def test_reverse_work_from_polarity_switch(self):
        self.assertEqual(oriented([(0, 0), (2, 7), (3, 11)], True), [(0, 0), (1, 4), (3, 11)])

    def test_union_and_exact_interpolation(self):
        a = [(0, 0), (2, 5), (4, 11)]
        b = [(0, 0), (3, 7), (5, 12)]
        knots = depth_knots([a, b], [1, 4])
        self.assertEqual(knots, [0, 1, 2, 3, 4])
        self.assertEqual(list(scan_values(a, knots)), [0, Q(5, 2), 5, 8, 11])

    def test_signed_length_and_equality(self):
        self.assertEqual(positive_length(0, 3, Q(-1), Q(2)), 2)
        self.assertEqual(positive_length(0, 3, 0, 0), 0)
        profile = Profile(0)
        for q, work in [(1, 0), (2, 0), (3, 1), (4, -1)]:
            profile.add(q, Q(work))
        self.assertEqual(profile.report(4)["nominal_depth_fractions"],
                         {"equal": Q(1, 2), "positive": Q(3, 8), "negative": Q(1, 8)})

    def test_zero_limit_and_bias_guarantees(self):
        profile = Profile(20)
        for fraction, work in [(Q(1, 2), Q(1, 50)), (1, Q(1, 100))]:
            profile.add(int(fraction * UNIT), work * UNIT)
        result = profile.report(4)
        self.assertEqual(result["gap_range_mV"], [10, 40])
        self.assertEqual(result["first_extreme_depths_mAh"], [1000, 0])
        self.assertEqual(result["bias_guaranteed_depth_fractions"],
                         {"positive": Q(3, 4), "negative": 0, "unresolved": Q(1, 4)})
        self.assertEqual(result["full_depth_independent_bias_limit_mV_per_branch"], Q(5, 2))


if __name__ == "__main__":
    unittest.main()
