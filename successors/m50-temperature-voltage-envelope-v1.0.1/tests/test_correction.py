"""Cover interior knots with different total charge for each cell trace."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_corrected import original, original_points, points


class AxisCorrectionTests(unittest.TestCase):
    def test_reflection_preserves_interior_knots_of_both_traces(self):
        a = original.Profile(tuple(map(Q, (0, 1, 4))), tuple(map(Q, (4, 3, 2))))
        b = original.Profile(tuple(map(Q, (0, 1, 5))), tuple(map(Q, (4, 3, 2))))
        profiles, cutoff = [(a, a, a), (b, b, b)], [Q(1), Q(1)]
        broken, fixed = original_points(profiles, cutoff, True, False), points(profiles, cutoff, True, False)
        self.assertEqual([r[0] for r in broken], [0, 1, 4])
        self.assertEqual([r[0] for r in fixed], [0, 3, 4])
        self.assertEqual([r[:2] for r in fixed], original.parent.common_window([a, b], True))
        self.assertEqual(points(profiles, cutoff, False, True), original_points(profiles, cutoff, False, True))
