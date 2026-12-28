from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_continuous import analytic_piece, local_quadratic, primary_segments, summarize_gaps, trace_knots
from audit_continuous import midpoint_pieces


class ContinuousResidualTests(unittest.TestCase):
    def test_linear_products_have_an_interior_residual_extremum(self):
        x = [Q(0), Q(1)]
        zero = [Q(0), Q(0)]
        slow, fast = (x, zero, zero), (x, zero, [Q(0), Q(-1)])
        pulse = x, [Q(1), Q(0)]
        fit = tuple(map(Q, (1, 0, 0, 0)))
        args = (Q(0), Q(1), Q(0), slow, fast, pulse, fit)
        samples = list(primary_segments(*args))
        self.assertEqual(samples, list(midpoint_pieces(*args)))
        self.assertEqual(samples, [([(Q(0), Q(0)), (Q(1), Q(0)), (Q(1, 2), Q(1, 4))], Q(1, 6))])

    def test_both_shifted_static_grids_and_nominal_pulse_grid_are_preserved(self):
        a = ([Q(0), Q(1, 2), Q(7, 10), Q(1)], [], [])
        b = ([Q(0), Q(1, 4), Q(1, 2), Q(1)], [], [])
        p = ([Q(0), Q(3, 10), Q(1)], [])
        self.assertEqual(trace_knots(a, b, p, Q(1, 10), Q(1, 5), Q(4, 5)),
                         [Q(1, 5), Q(3, 10), Q(2, 5), Q(3, 5), Q(4, 5)])

    def test_certified_rounding_of_negative_work_error(self):
        def intervals(a, b):
            yield analytic_piece(a, b, (Q(0), Q(-1), Q(1)))

        gap = summarize_gaps([Q(0), Q(1)], 10**12, intervals)[0]
        self.assertEqual(gap["work_error_pWh"], [-166666666667, -166666666666])
        self.assertEqual(gap["minimum_q_V"], (Q(1, 2), Q(-1, 4)))

    def test_coefficients_retain_affine_origin_and_knot_spacing(self):
        left = tuple(map(Q, (5, 1, 3)))
        right = tuple(map(Q, (8, 2, 5)))
        self.assertEqual(local_quadratic(left, right, Q(1, 2), Q(1, 4), 2, 1, 4),
                         (Q(-4), Q(-8), Q(-4)))
