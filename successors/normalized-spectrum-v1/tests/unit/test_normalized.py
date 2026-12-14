import copy
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import audit
import inherited
import kernel
import record


def config():
    p = record.load(HERE / 'protocol.json')
    p['discovery']['initial_source_indices'] = list(range(5))
    p['discovery']['maximum_row_generation_solves'] = 2
    return p


class NormalizedControls(unittest.TestCase):
    def test_initial_dictionary(self):
        rates = kernel.initial_rates(config())
        self.assertEqual(len(rates), 45)
        self.assertEqual(rates[0], 0)
        self.assertIsNone(rates[-1])

    def test_boundary_strict_nonattainment(self):
        self.assertTrue(kernel.strict_boundary(list(map(F, ['3', '2', '2.002', '1'])), F('.001'))['nonattainment_exclusion'])

    def test_constant_exception(self):
        self.assertFalse(kernel.strict_boundary(list(map(F, ['2', '2.002'])), F('.001'))['nonattainment_exclusion'])

    def test_strictly_decreasing_not_refused(self):
        self.assertFalse(kernel.strict_boundary(list(map(F, ['3', '2', '1'])), F('.001'))['nonattainment_exclusion'])

    def test_boundary_positive_domain(self):
        with self.assertRaises(AssertionError):
            kernel.strict_boundary([F(1), F(0)], F(0))

    def test_normalized_endpoints(self):
        for x in [F(0), F(1, 256), F(1), F(100), None]:
            self.assertEqual(inherited.kernel.ratio(F(0), x), (1, 1))
            self.assertEqual(audit.ratio(F(1), x), (0, 0))

    def test_closure_linear(self):
        self.assertEqual(inherited.kernel.ratio(F(1, 3), F(0)), (F(2, 3), F(2, 3)))
        self.assertEqual(audit.ratio(F(1, 3), F(0)), (F(2, 3), F(2, 3)))

    def test_high_precision_ratio_controls(self):
        with localcontext() as c:
            c.prec = 70
            for x in [F(1, 4096), F(1), F(16), F(256)]:
                for a in [F(1, 1440), F(1, 2), F(9, 10)]:
                    q, t = Decimal(x.numerator) / Decimal(x.denominator), Decimal(a.numerator) / Decimal(a.denominator)
                    expected = F(((-t * q).exp() - (-q).exp()) / (1 - (-q).exp()))
                    for fn in [inherited.kernel.ratio, audit.ratio]:
                        lo, hi = fn(a, x)
                        self.assertLessEqual(lo, expected)
                        self.assertLessEqual(expected, hi)

    def test_ratio_rate_monotonic_controls(self):
        values = [audit.ratio(F(1, 3), x) for x in [F(0), F(1), F(2), F(8), None]]
        for a, b in zip(values, values[1:]):
            self.assertGreaterEqual(a[1], b[0])

    def test_weight_normalization(self):
        q = kernel.normalized_weights({0: 3., 1: -2.}, 5, 40)
        self.assertEqual(sum(v for i, v in q), 0)
        self.assertLessEqual(sum(abs(v) for i, v in q), 1)

    def test_empty_dual_cover(self):
        c = inherited.kernel.cover([], [F(0), F(1)], config())
        self.assertEqual(c['B_upper'], 0)
        self.assertEqual(c['breakpoints_x'], [0, None])

    def test_positive_endpoint_repair(self):
        p = config()
        q, alpha = [[0, F(1, 2)], [1, F(-1, 2)]], [F(0), F(1)]
        c = inherited.kernel.cover(q, alpha, p)
        repaired = inherited.kernel.repair(q, c['B_upper'], 2)
        self.assertEqual(c['B_upper'], F(1, 2))
        self.assertEqual(repaired, [])

    def test_constant_primal(self):
        d = kernel.primal({'rates_x': [F(1)], 'masses_V': [F(0)], 'offset_relative_to_last_V': F(0)},
            [F(0), F(1)], [F(3), F(3)])
        self.assertEqual(d['full_point_error_upper_V'], 0)
        self.assertEqual(d['finite_modes'], [])

    def test_slow_closure_is_finite(self):
        alpha = [F(i, 4) for i in range(5)]
        d = kernel.primal({'rates_x': [F(0)], 'masses_V': [F(1)], 'offset_relative_to_last_V': F(0)}, alpha, [1 - a for a in alpha])
        self.assertEqual(d['finite_modes'][0]['finite_x'], F(1, 1 << 32))
        self.assertLess(d['full_point_error_upper_V'], F(1, 1000000))

    def test_fast_closure_is_finite(self):
        alpha, y = [F(0), F(1, 4), F(1)], [F(1), F(0), F(0)]
        d = kernel.primal({'rates_x': [None], 'masses_V': [F(1)], 'offset_relative_to_last_V': F(0)}, alpha, y)
        self.assertEqual(d['finite_modes'][0]['finite_x'], 256)
        self.assertLess(d['full_point_error_upper_V'], F(1, 1000000))

    def test_negative_mass_refused(self):
        with self.assertRaises(AssertionError):
            kernel.primal({'rates_x': [1], 'masses_V': [-1], 'offset_relative_to_last_V': 0}, [F(0), F(1)], [F(1), F(0)])

    def test_small_floating_discovery_has_checked_primal(self):
        alpha = [F(i, 4) for i in range(5)]
        y = [1 - a for a in alpha]
        proposal = kernel.discover(alpha, y, [F(0), F(1), None], config())
        c = kernel.certify(proposal, alpha, y, config())
        self.assertLess(c['primal']['full_point_error_upper_V'], F(1, 1000000))
        self.assertTrue(proposal['floating_steps'])

    def test_complete_small_certificate_audit(self):
        alpha, y = [F(i, 4) for i in range(5)], [F(1) - F(i, 4) for i in range(5)]
        proposal = kernel.discover(alpha, y, [F(0), F(1), None], config())
        c = kernel.certify(proposal, alpha, y, config())
        upper, lower = audit.certificate(record.pack(c), record.pack(proposal), alpha, y, config())
        self.assertGreaterEqual(upper, lower)

    def test_corrupt_prediction_refused(self):
        alpha, y = [F(0), F(1)], [F(3), F(3)]
        proposal = {'rates_x': [F(1)], 'masses_V': [F(0)], 'offset_relative_to_last_V': F(0), 'raw_signed_weights': []}
        c = record.pack(kernel.certify(proposal, alpha, y, config()))
        c['primal']['prediction_enclosures'][0][0] = 0
        with self.assertRaises(AssertionError):
            audit.certificate(c, record.pack(proposal), alpha, y, config())

    def test_enrichment_and_exhaustion(self):
        rates = [F(0), F(1), None]
        c = {'cover': {'lower_witness': {'kind': 'POINT', 'x': F(2)}}}
        self.assertEqual(kernel.enrich(rates, c), [F(0), F(1), F(3, 2), F(2), F(5, 2), None])
        self.assertEqual(kernel.enrich(rates, {'cover': {'lower_witness': {'kind': 'ZERO_FLOOR', 'x': None}}}), rates)


if __name__ == '__main__':
    unittest.main()
