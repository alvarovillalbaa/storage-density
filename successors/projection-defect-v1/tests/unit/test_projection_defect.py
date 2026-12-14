"""T1 interval/record controls and T2 authored dimensionless reflection cases."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import independent as secondary
import kernel
import record

W = Q(201, 100)


class ExactIntervals(unittest.TestCase):
    def test_outward_rounding(self):
        a, b = kernel.rounded(Q(1, 3), Q(1, 3))
        self.assertTrue(a < Q(1, 3) < b)

    def test_exact_dyadic(self):
        self.assertEqual(kernel.rounded(Q(1, 4), Q(1, 4)), [Q(1, 4), Q(1, 4)])

    def test_series_log_ratio(self):
        a, b = kernel.derivative_ratio(Q(1, 8))
        c, d = secondary.ratio(Q(1, 8))
        self.assertTrue(a <= c <= d <= b)

    def test_root_at_critical(self):
        self.assertEqual(kernel.binodal(2), [0, 0])

    def test_critical_derivative_normalization(self):
        for ratio in [kernel.derivative_ratio, secondary.ratio]:
            a, b = ratio(Q(1, 2**20))
            self.assertTrue(2 < a <= b < 2+Q(1, 10**10))

    def test_root_signs_and_width(self):
        a, b = kernel.binodal(Q(201, 100))
        self.assertLess(kernel.derivative_ratio(a)[1], W)
        self.assertGreater(kernel.derivative_ratio(b)[0], W)
        self.assertEqual(b-a, Q(1, 2**98))

    def test_root_monotonicity(self):
        self.assertLess(kernel.binodal(Q(2001, 1000))[1], kernel.binodal(W)[0])

    def test_bulk_depth_positive(self):
        a, b = kernel.bulk_depth(W)['depth']
        self.assertTrue(0 < a <= b < 3*(W-2)**2/16)

    def test_separate_bulk_depth(self):
        self.assertEqual(kernel.bulk_depth(W), secondary.well(W))

    def test_zero_bulk_depth(self):
        self.assertEqual(kernel.bulk_depth(Q(2))['depth'], [0, 0])

    def test_bulk_root_domain(self):
        for x in [Q(199, 100), Q(22, 10)]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                kernel.binodal(x)


class ReflectionControls(unittest.TestCase):
    def test_zero_cosine(self):
        self.assertEqual(kernel.cosine_energy(W, Q(1, 200), 0), [0, 0])

    def test_closed_cosine_parity(self):
        args = W, Q(3, 1000), Q(1, 500)
        self.assertEqual(kernel.cosine_energy(*args), secondary.cosine(*args))

    def test_below_gate_cosine(self):
        self.assertLess(kernel.cosine_energy(W, Q(3, 1000), Q(1, 500))[1], 0)

    def test_gate_cosine_positive(self):
        self.assertGreater(kernel.cosine_energy(W, Q(1, 200), Q(1, 500))[0], 0)

    def test_gate_included(self):
        r = kernel.bounds(W, [Q(1, 200)]*2)
        self.assertEqual(r['status'], 'EXACT_GLOBAL_MINIMUM_BY_PARENT')
        self.assertEqual(r['projection_deficit_interval'], [0, 0])

    def test_above_gate_exact(self):
        self.assertEqual(kernel.bounds(W, [Q(1, 100)]*2)['fundamental_global_energy_gap_interval'], [0, 0])

    def test_positive_deficit_is_not_global_failure(self):
        r = kernel.bounds(W, [Q(3, 1000)]*2)
        self.assertGreater(r['projection_deficit_interval'][0], 0)
        self.assertEqual(r['fundamental_global_energy_gap_interval'][0], 0)
        self.assertFalse(r['global_fundamental_failure_proven'])
        self.assertFalse(r['new_global_fundamental_certificate'])

    def test_gate_straddling(self):
        r = kernel.bounds(W, [Q(49, 10000), Q(51, 10000)])
        self.assertEqual(r['status'], 'GATE_STRADDLING_GLOBAL_GAP_BOUNDED')
        self.assertEqual(r['projection_deficit_interval'][0], 0)
        self.assertGreater(r['projection_deficit_interval'][1], 0)

    def test_scaled_stiffness_factor_four(self):
        r = kernel.bounds(W, [Q(3, 1000), Q(31, 10000)])
        self.assertEqual(r['scaled_stiffness_interval'], [Q(3, 250), Q(31, 2500)])
        self.assertEqual(r['scaled_minimum_class'], 'REFLECTED_FUNDAMENTALS')

    def test_fixed_witness_uses_high_stiffness(self):
        r = kernel.bounds(W, [Q(3, 1000), Q(31, 10000)])
        self.assertEqual(r['cosine_squared_amplitude'], Q(19, 10000))

    def test_symmetry_bound(self):
        r = kernel.bounds(W, [Q(3, 1000)]*2)
        self.assertEqual(r['even_component_L2_squared_upper_for_global_minimizer'], Q(3, 1000))

    def test_separate_complete_bounds(self):
        interval = [Q(3, 1000), Q(31, 10000)]
        self.assertEqual(kernel.bounds(W, interval), secondary.bounds(W, interval))

    def test_bad_branch_intervals(self):
        for pair in [[0, Q(1, 100)], [Q(1, 100), Q(1, 1000)], [Q(1, 50)]*2]:
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                kernel.bounds(W, pair)

    def test_bad_interaction(self):
        with self.assertRaises(ValueError):
            kernel.bounds(2, [Q(1, 100)]*2)

    def test_invalid_cosine(self):
        with self.assertRaises(ValueError):
            kernel.cosine_energy(W, Q(1, 100), Q(1, 4))


class Records(unittest.TestCase):
    def test_strict_json(self):
        for raw in ['{"a":1,"a":2}', '{"a":NaN}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                record.decode(raw)

    def test_exclusive_records(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'r.json'
            record.write(p, {'x': Q(1, 3)})
            with self.assertRaises(FileExistsError):
                record.write(p, {})

    def test_confined_source(self):
        with self.assertRaises(ValueError):
            record.child(record.HERE, '../outside')

    def test_boolean_identity(self):
        self.assertNotEqual(record.encoded({'id': 0}), record.encoded({'id': False}))


if __name__ == '__main__':
    unittest.main()
