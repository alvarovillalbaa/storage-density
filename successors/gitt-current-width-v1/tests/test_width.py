from fractions import Fraction as Q
import unittest

from run_width import minimize_width
from audit_width import feasible
from offsets import Observation


def row(file, pulse, lo, hi, low_slope, high_slope):
    return Observation(file, pulse, (Q(lo), Q(hi)), (Q(low_slope), Q(high_slope)))


class WidthTests(unittest.TestCase):
    def test_shared_radius_attains_an_exact_interior_optimum(self):
        rows = [row(0, 1, 0, 0, 0, 0), row(0, 2, 2, 6, 5, 5)]
        fraction, values, _ = minimize_width(rows, 1, Q(0), Q(1))
        self.assertEqual(fraction, Q(1, 2))
        self.assertEqual(values[2] - values[1], 5)
        independent = [(r.file, *r.charge, *r.slope) for r in rows]
        self.assertEqual(feasible(independent, 1, Q(0), Q(1), fraction, False)[0], True)
        self.assertEqual(feasible(independent, 1, Q(0), Q(1), fraction, True)[0], False)

    def test_trapezoidal_fit(self):
        rows = [row(0, 1, 0, 0, 0, 0), row(0, 2, 2, 6, 4, 4)]
        self.assertEqual(minimize_width(rows, 1, Q(0), Q(1))[0], 0)

    def test_endpoint_feasibility_and_exclusion(self):
        rows = [row(0, 1, 0, 0, 0, 0), row(0, 2, 2, 6, 6, 6)]
        self.assertEqual(minimize_width(rows, 1, Q(0), Q(1))[0], 1)
        self.assertIsNone(minimize_width(rows, 1, Q(0), Q(9, 10))[0])

    def test_ambiguous_between_file_directions(self):
        rows = [row(0, 1, 0, 4, 0, 0), row(1, 1, 0, 4, 3, 3)]
        fraction, values, _ = minimize_width(rows, 2, Q(1), Q(1))
        self.assertEqual(fraction, Q(1, 2))
        self.assertEqual(abs(values[3] - values[2]), 3)
