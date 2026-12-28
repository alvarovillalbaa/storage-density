"""T2 authored moment-polynomial controls."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import refine
import refine_audit


class Moments(unittest.TestCase):
    def test_zero_minimum(self):
        self.assertEqual(refine.minimize(F(0), 2, 80)['polynomial_minimum_enclosure'], ['0', '0'])

    def test_quartic_closed_minimum(self):
        r = refine.minimize(F(-1, 10), 2, 80); lo, hi = map(F, r['polynomial_minimum_enclosure'])
        self.assertLessEqual(lo, F(-3, 1600)); self.assertGreaterEqual(hi, F(-3, 1600))

    def test_endpoint_minimum(self):
        r = refine.minimize(F(-4), 2, 80); self.assertEqual(r['variance_bracket'], ['1/4', '1/4'])

    def test_direct_evaluator(self):
        for degree in [2, 8, 32]:
            for s in [F(0), F(1, 8), F(1, 4)]:
                v, d = refine_audit.evaluate(F(-1), degree, s)
                self.assertEqual((v, d), (refine.polynomial(F(-1), degree, s), refine.polynomial(F(-1), degree, s, True)))

    def test_positive_extra_terms(self):
        self.assertLess(refine.polynomial(F(-1), 2, F(1, 8)), refine.polynomial(F(-1), 8, F(1, 8)))

    def test_domain(self):
        with self.assertRaises(ValueError):
            refine.polynomial(F(0), 2, F(1, 2))


if __name__ == '__main__':
    unittest.main()
