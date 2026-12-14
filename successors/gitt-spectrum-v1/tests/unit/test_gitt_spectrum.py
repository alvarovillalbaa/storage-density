"""T2 authored curves and refusals;never reads the empirical cohort."""
from copy import deepcopy
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import record
import kernel
import audit

class SpectrumControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = record.numerical()
        cls.secondary = record.numerical(secondary=True)

    def fixture(self):
        alpha = [F(0), F(1, 1000), F(1, 7), F(1, 2), F(5, 6), F(1)]
        proposal = {'rates_x': ['2', '20'], 'masses_V': ['1/50', '3/100'], 'offset_relative_to_last_V': '0'}
        y = []
        with localcontext() as ctx:
            ctx.prec = 90
            for a in alpha:
                value = Decimal('3.5')
                for rate, mass in [(2, Decimal('.02')), (20, Decimal('.03'))]:
                    x = Decimal(rate)
                    t = Decimal(a.numerator)/Decimal(a.denominator)
                    value += mass*((-t*x).exp()-(-x).exp())/(1-(-x).exp())
                y.append(F(value))
        c = record.pack(self.old.primal(proposal, alpha, y))
        rows = c.pop('prediction_enclosures')
        return proposal, alpha, y, c, rows

    def check(self, fixture):
        proposal, a, y, c, rows = fixture
        return audit.prediction(c, proposal, a, y, rows, self.secondary)

    def test_unequal_clock_two_mode_full_curve(self):
        self.assertLess(self.check(self.fixture()), F(1, 10**10))

    def test_primary_and_positive_series_contain_decimal(self):
        with localcontext() as ctx:
            ctx.prec = 90
            for x in [F(0), F(1, 10**9), F(1, 8), F(5), F(63), F(80)]:
                actual = F((-Decimal(x.numerator)/Decimal(x.denominator)).exp())
                for engine in [self.old.inherited.kernel, self.secondary]:
                    lo, hi = engine.expminus(x)
                    self.assertLessEqual(lo, actual)
                    self.assertGreaterEqual(hi, actual)

    def test_very_slow_finite_mode(self):
        x = F(1, 2**32)
        lo, hi = self.secondary.ratio(F(1, 3), x)
        self.assertLessEqual(lo, F(2, 3))
        self.assertLess(hi-lo, F(1, 10**12))

    def test_fast_endpoint_spike_is_replaced(self):
        a = [F(0), F(1, 100), F(1)]
        proposal = {'rates_x': [None], 'masses_V': ['1/10'], 'offset_relative_to_last_V': '0'}
        result = self.old.primal(proposal, a, [F(0)]*3)
        self.assertEqual(result['finite_modes'][0]['finite_x'], 6400)

    def test_slow_closure_is_replaced(self):
        result = self.old.primal({'rates_x': ['0'], 'masses_V': ['1'], 'offset_relative_to_last_V': '0'}, [F(0), F(1)], [F(0), F(0)])
        self.assertEqual(result['finite_modes'][0]['finite_x'], F(1, 2**32))

    def test_zero_mass_does_not_add_mode(self):
        p, a, y, _, _ = self.fixture()
        p['rates_x'].append('200')
        p['masses_V'].append('0')
        self.assertEqual(len(self.old.primal(p, a, y)['finite_modes']), 2)

    def test_constant_curve_zero_spectrum(self):
        p = {'rates_x': ['1'], 'masses_V': ['0'], 'offset_relative_to_last_V': '0'}
        a, y = [F(0), F(1, 3), F(1)], [F(3)]*3
        c = record.pack(self.old.primal(p, a, y))
        rows = c.pop('prediction_enclosures')
        self.assertEqual(audit.prediction(c, p, a, y, rows, self.secondary), 0)

    def test_sign_orientation_is_symmetric_for_absolute_error(self):
        p, a, y, c, rows = self.fixture()
        self.assertEqual(self.check((p, a, y, c, rows)), F(c['full_point_error_upper_V']))
        # The source z=-y uses the opposite authored recovery orientation.
        z = [-v for v in y]
        self.assertEqual([abs(-F(r[0], 2**40)-v) for r, v in zip(rows, z)], [abs(F(r[0], 2**40)-v) for r, v in zip(rows, y)])

    def test_wrong_prediction_hash_refused(self):
        f = self.fixture()
        f[3]['prediction_enclosure_sha256'] = '0'*64
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_coherently_wrong_prediction_interval_refused(self):
        f = self.fixture()
        f[4][2] = [0, 0]
        f[3]['prediction_enclosure_sha256'] = record.digest(f[4])
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_zero_rate_as_finite_mode_refused(self):
        f = self.fixture()
        f[3]['finite_modes'][0]['finite_x'] = '0'
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_negative_mass_refused(self):
        f = self.fixture()
        f[0]['masses_V'][0] = '-1'
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_wrong_last_anchor_refused(self):
        f = self.fixture()
        f[3]['anchor_last_oriented_V'] = '0'
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_optimistically_smaller_error_refused(self):
        f = self.fixture()
        f[3]['full_point_error_upper_V'] = '0'
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_omitted_point_refused(self):
        f = self.fixture()
        f[4].pop()
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_wrong_worst_point_refused(self):
        f = self.fixture()
        f[3]['worst_source_index'] = (f[3]['worst_source_index']+1)%len(f[1])
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_timestamp_shift_changes_normalized_shape(self):
        f = self.fixture()
        f[1][2] = F(1, 4)
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_refinement_preserves_every_old_finite_rate(self):
        rates = [F(0), F(1), F(4), None]
        new = kernel.refine(rates)
        self.assertEqual(new, [F(0), F(1, 2), F(1), F(5, 2), F(4), None])

    def test_negative_exponential_argument_refused(self):
        with self.assertRaises((ValueError, AssertionError)):
            self.old.inherited.kernel.expminus(F(-1))

    def test_finite_conversion_remains_positive_after_refinement(self):
        rates = kernel.refine([F(0), F(1), None])
        p = {'rates_x': rates, 'masses_V': [F(1)]*len(rates), 'offset_relative_to_last_V': F(0)}
        c = kernel.certify(self.old, p, [F(0), F(1, 3), F(1)], [F(0)]*3)
        self.assertTrue(all(m['finite_x'] > 0 for m in c['finite_modes']))

if __name__ == '__main__':
    unittest.main()
