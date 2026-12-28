from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_robust_pulse import Faces, finite_fit
from audit_robust_pulse import certified_lower, maxima


class RobustPulseTests(unittest.TestCase):
    def test_sloped_quadratic_vertex(self):
        lo, hi, radius = Q(1), Q(2), Q(1, 5)
        grid = [Q(0), Q(3)]
        trace = grid, [Q(0), Q(0)], [Q(0), Q(0)]
        fast = grid, [Q(0), Q(0)], grid
        role = trace, fast, ([lo, hi], [Q(2), Q(1)]), Q(0)
        fit = {"gain": Q(1), "offset_V": Q(0), "slope_V_per_Ah": Q(0)}
        value, point, _ = Faces([lo, hi], role, radius).maximum(fit, 16, None)
        self.assertEqual(value, -Q(64, 25))
        self.assertEqual(point, (Q(7, 5), Q(8, 5)))
        self.assertEqual(maxima([lo, hi], role, radius, None, (Q(1), Q(0), Q(0)))[0], abs(value))

    def test_vertical_support_certificate(self):
        grid = [Q(0), Q(3)]
        slow = grid, grid, [Q(0), Q(0)]
        fast = grid, [Q(0), Q(0)], [Q(0), Q(0)]
        role = slow, fast, (grid, grid), Q(0)
        support = [(Q(1), Q(0)), (Q(1), Q(2)), (Q(2), Q(2))]
        lower, fit, terms = finite_fit(role, support, Q(1))
        self.assertEqual((lower, fit["gain"]), (Q(1), Q(0)))
        self.assertEqual(certified_lower(role, support, terms), lower)
