"""T2 authored arithmetic/variational controls, not physical evidence."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numeric as nm
import independent as other


class StationaryControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = nm.nodes(64)
        cls.branch = nm.integrals('5', '1/8', cls.grid)
        cls.cross = other.calculate('5', '1/8', other.prepare(128))

    def test_01_pi_enclosure(self):
        lo, hi = nm.pi_bounds()
        self.assertTrue(Q('3.141592653589793238462643383279') < lo < hi < Q('3.141592653589793238462643383280'))

    def test_02_directed_rational(self):
        lo, hi = nm.interval(Q(1, 7))
        self.assertLessEqual(Q(lo), Q(1, 7)); self.assertGreaterEqual(Q(hi), Q(1, 7))

    def test_03_signed_product(self):
        lo, hi = nm.mul((D(-2), D(3)), (D(-5), D(7)))
        self.assertEqual((lo, hi), (D(-15), D(21)))

    def test_04_zero_division_refusal(self):
        with self.assertRaises(ValueError):
            nm.div(nm.interval(1), (D(-1), D(1)))

    def test_05_sqrt_contains(self):
        lo, hi = nm.sqrt(nm.interval(2))
        self.assertLess(Q(lo)**2, 2); self.assertGreater(Q(hi)**2, 2)

    def test_06_negative_sqrt_refusal(self):
        with self.assertRaises(ValueError):
            nm.sqrt(nm.interval(-1))

    def test_07_trig_midpoint(self):
        lo, hi = self.grid[32]
        self.assertLessEqual(Q(lo), Q(1, 2)); self.assertGreaterEqual(Q(hi), Q(1, 2))

    def test_08_trig_endpoints(self):
        self.assertEqual(self.grid[0], nm.interval(0)); self.assertEqual(self.grid[-1], nm.interval(1))

    def test_09_grid_refusal(self):
        with self.assertRaises(ValueError):
            nm.nodes(7)

    def test_10_amplitude_domain(self):
        for delta in ['0', '1/2', '-1/8']:
            with self.assertRaises(ValueError):
                nm.coefficients(5, delta)

    def test_11_convex_no_orbit(self):
        self.assertEqual(nm.integrals('2', '1/8', self.grid)['status'], 'NO_SYMMETRIC_MONOTONE_ORBIT')

    def test_12_beyond_well_no_orbit(self):
        self.assertEqual(nm.integrals('5/2', '7/16', self.grid)['status'], 'NO_SYMMETRIC_MONOTONE_ORBIT')

    def test_13_logarithmic_endpoint(self):
        with localcontext() as ctx:
            ctx.prec = 100
            actual = self.cross['endpoint']
            lo, hi = map(other.value, self.branch['endpoint'])
            self.assertLessEqual(lo, actual); self.assertLessEqual(actual, hi)

    def test_14_finer_log_integrals(self):
        with localcontext() as ctx:
            ctx.prec = 100
            for key in ['J', 'K', 'b', 'gradient', 'energy_change']:
                lo, hi = map(other.value, self.branch[key]); a, b = self.cross[key]
                self.assertLessEqual(lo, a, key); self.assertLessEqual(b, hi, key)

    def test_15_gradient_and_critical(self):
        self.assertGreater(self.branch['gradient'][0], 0)
        self.assertLess(self.branch['b'][1], 6)

    def test_16_outward_dyadic(self):
        a, b = nm.dyadic(nm.interval(Q(-1, 7)))
        self.assertLessEqual(a, Q(-1, 7)); self.assertGreaterEqual(b, Q(-1, 7))

    def test_17_denominator_monotonicity(self):
        coeff, tail, _, _ = nm.coefficients(5, Q(1, 8))
        a = nm.denominator(5, coeff, tail, nm.interval(0))
        b = nm.denominator(5, coeff, tail, nm.interval(1))
        self.assertGreater(a[0], b[1])

    def test_18_reflected_competitor(self):
        lo, hi = self.branch['gradient']
        for n in [2, 3]:
            self.assertLess(-(1-Q(1, n*n))*lo, 0)
            self.assertLess(-(1-Q(1, n*n))*hi, 0)


if __name__ == '__main__':
    unittest.main()
