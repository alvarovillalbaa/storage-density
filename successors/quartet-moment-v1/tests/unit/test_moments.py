from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import model
import audit


class MomentTests(unittest.TestCase):
    def agree(self, y, e, expected):
        self.assertEqual(model.feasible(y, e), expected)
        self.assertEqual(audit.decide(y, e), expected)

    def test_constant(self):
        self.agree([7, 7, 7, 7], 0, True)

    def test_single_mode(self):
        self.agree([8, 4, 2, 1], 0, True)

    def test_two_modes(self):
        self.agree([128, 80, 52, 35], 0, True)

    def test_zero_endpoint_closure(self):
        self.agree([1, 0, 0, 0], 0, True)

    def test_one_endpoint_closure(self):
        self.agree([3, 2, 1, 0], 0, True)

    def test_monotone_refusal(self):
        self.agree([0, 1, 0, 0], 0, False)

    def test_convex_refusal(self):
        self.agree([6, 5, 3, 0], 0, False)

    def test_logconvex_stronger_than_shape(self):
        self.agree([6, 3, 1, 0], 0, False)

    def test_strict_square_margin(self):
        self.agree([6, 3, 1, 0], F(1, 100), False)

    def test_common_intersection_boundary(self):
        self.agree([0, 1, 0, 0], F(1, 2), True)

    def test_below_common_intersection(self):
        self.agree([0, 1, 0, 0], F(49, 100), False)

    def test_translation(self):
        self.agree([10**30 + v for v in [8, 4, 2, 1]], 0, True)

    def test_positive_scaling(self):
        self.agree([F(v, 7) for v in [6, 3, 1, 0]], F(1, 700), False)

    def test_zero_first_mass(self):
        self.agree([2, 2, 1, 0], 0, False)

    def test_zero_second_mass(self):
        self.agree([2, 1, 1, 1], 0, True)

    def test_negative_mass(self):
        self.agree([-3, -2, -1, 0], 0, False)

    def test_wrong_tuple_length(self):
        with self.assertRaises(ValueError):
            model.feasible([1, 0], 0)
        with self.assertRaises(ValueError):
            audit.decide([1, 0], 0)

    def test_negative_allowance(self):
        with self.assertRaises(ValueError):
            model.feasible([1, 0, 0, 0], -1)
        with self.assertRaises(ValueError):
            audit.decide([1, 0, 0, 0], -1)

    def test_independent_integer_lattice(self):
        for y in product(range(-1, 3), repeat=4):
            for e in [0, F(1, 4), F(1, 2), 1]:
                self.assertEqual(model.feasible(y, e), audit.decide(y, e), (y, e))

    def test_budget_nesting(self):
        for y in product(range(3), repeat=4):
            answers = [model.feasible(y, e) for e in [0, F(1, 10), F(1, 2), 1, 2]]
            self.assertEqual(answers, sorted(answers), y)

    def test_exact_degenerate_polygon(self):
        self.assertEqual(model.clip([(0, 0), (1, 0)], 1, 0, 0), [(0, 0)])

    def test_empty_polygon(self):
        self.assertEqual(model.clip([(0, 0), (1, 0)], 1, 0, -1), [])

    def test_atom_reconstruction(self):
        for a, b, c in [(9, 3, 2), (8, 4, 2), (7, 2, 1)]:
            x, m, at_zero = F(c, b), F(b * b, c), a - F(b * b, c)
            self.assertGreaterEqual(at_zero, 0)
            self.assertEqual((m + at_zero, m * x, m * x * x), (a, b, c))

    def test_clock_is_not_nominal_index(self):
        t = list(map(F, ['0', '0.0166666666666667', '0.0333333333333333', '0.05']))
        self.assertFalse(t[1] - t[0] == t[2] - t[1] == t[3] - t[2])


if __name__ == '__main__':
    unittest.main()
