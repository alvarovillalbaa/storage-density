"""T1 exact geometry/duality and T2 authored voltage pairs; no source fits."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record
import source


def points(values):
    return [(Q(x), Q(y), i) for i, (x, y) in enumerate(values)]


TRIANGLE = points([(0, 0), (1, 1), (2, 0)])


class Affinity(unittest.TestCase):
    def check(self, values):
        result = kernel.fit(values)
        verified = audit.certificate(values, record.pack(result))
        self.assertEqual(verified['minimum_uniform_residual_V'], result['minimum_uniform_residual_V'])
        return result

    def test_exact_positive_affine_relation(self):
        r = self.check(points([(0, 1), (1, 3), (2, 5)]))
        self.assertEqual((r['slope_V_per_V'], r['offset_V'], r['minimum_uniform_residual_V']), (2, 1, 0))

    def test_exact_negative_gain_is_allowed(self):
        r = self.check(points([(0, 1), (1, -1), (2, -3)]))
        self.assertEqual(r['slope_V_per_V'], -2)

    def test_triangle_has_nonzero_global_residual(self):
        r = self.check(TRIANGLE)
        self.assertEqual((r['slope_V_per_V'], r['offset_V'], r['minimum_uniform_residual_V']), (0, Q(1, 2), Q(1, 2)))
        self.assertEqual(len(r['dual']), 3)

    def test_dual_cancels_two_regression_directions(self):
        r = self.check(TRIANGLE)
        self.assertEqual(sum(e['weight'] for e in r['dual']), 0)
        self.assertEqual(sum(e['weight']*e['sensor_top_V'] for e in r['dual']), 0)
        self.assertEqual(sum(abs(e['weight']) for e in r['dual']), 1)

    def test_two_points_fit_exactly(self):
        self.assertEqual(self.check(points([(0, 2), (3, -1)]))['minimum_uniform_residual_V'], 0)

    def test_single_point_has_zero_residual(self):
        r = self.check(points([(7, 9)]))
        self.assertEqual(r['minimum_uniform_residual_V'], 0)
        self.assertEqual(r['dual'], [])

    def test_constant_predictor_keeps_target_range(self):
        r = self.check(points([(1, 1), (1, 3), (1, 7)]))
        self.assertEqual((r['slope_V_per_V'], r['offset_V'], r['minimum_uniform_residual_V']), (0, 4, 3))

    def test_all_equal_values(self):
        self.assertEqual(self.check(points([(2, 3), (2, 3), (2, 3)]))['minimum_uniform_residual_V'], 0)

    def test_collinear_duplicates_do_not_change_objective(self):
        base = self.check(TRIANGLE)
        extended = self.check(points([(0, 0), (1, 1), (2, 0), (1, 1), (1, 0)]))
        self.assertEqual(base['minimum_uniform_residual_V'], extended['minimum_uniform_residual_V'])

    def test_fractional_dyadic_data_remain_exact(self):
        r = self.check(points([(Q(1, 8), Q(1, 16)), (Q(1, 4), Q(3, 16)), (Q(3, 8), Q(1, 16))]))
        self.assertEqual(r['minimum_uniform_residual_V'], Q(1, 16))

    def test_vertical_translation_preserves_error(self):
        r = self.check([(x, y+7, i) for x, y, i in TRIANGLE])
        self.assertEqual(r['minimum_uniform_residual_V'], Q(1, 2))

    def test_predictor_translation_preserves_error(self):
        r = self.check([(x+9, y, i) for x, y, i in TRIANGLE])
        self.assertEqual(r['minimum_uniform_residual_V'], Q(1, 2))

    def test_vertical_scale_scales_error(self):
        r = self.check([(x, 4*y, i) for x, y, i in TRIANGLE])
        self.assertEqual(r['minimum_uniform_residual_V'], 2)

    def test_source_row_permutation_preserves_objective(self):
        # Reindex to retain the same chronological row contract.
        r = self.check(points([(2, 0), (0, 0), (1, 1)]))
        self.assertEqual(r['minimum_uniform_residual_V'], Q(1, 2))

    def test_empty_input_refused(self):
        with self.assertRaises(ValueError):
            kernel.fit([])

    def test_resource_cap_refused_without_false_incompatibility(self):
        with self.assertRaises(ValueError):
            kernel.fit(TRIANGLE, maximum_hull=2)

    def test_admitted_primal_cannot_have_smaller_error(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['minimum_uniform_residual_V'] = '0'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_looser_primal_without_matching_dual_is_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['minimum_uniform_residual_V'] = '1'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_wrong_gain_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['slope_V_per_V'] = '1'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_wrong_offset_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['offset_V'] = '0'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_wrong_dual_source_coordinate_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['dual'][0]['sensor_top_V'] = '99'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_wrong_dual_weight_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['dual'][0]['weight'] = '1'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_dual_point_omission_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['dual'].pop()
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_extreme_row_identity_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['positive_extreme_source_row'] = 999
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)

    def test_unscanned_outlier_breaks_old_certificate(self):
        r = record.pack(kernel.fit(TRIANGLE))
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE+[(Q(1), Q(7), 3)], r)

    def test_lexical_hex_matches_primary_number_reader(self):
        for token in ['0x0.0p+0', '-0x0.0p+0', '0x1.0000000000000p+0', '-0x1.8000000000000p-30', '0x0.0000000000001p-1022']:
            self.assertEqual(source.lexical(token), source.floating(token))

    def test_nonfinite_hex_refused(self):
        for parser in [source.lexical, source.floating]:
            with self.assertRaises(ValueError):
                parser('inf')

    def test_duplicate_source_row_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE+[(Q(1), Q(1), 1)], r)

    def test_duplicate_json_key_refused(self):
        with self.assertRaises(ValueError):
            record.decode(b'{"a":0,"a":1}')

    def test_noncanonical_rational_refused(self):
        r = record.pack(kernel.fit(TRIANGLE))
        r['offset_V'] = '2/4'
        with self.assertRaises(ValueError):
            audit.certificate(TRIANGLE, r)


if __name__ == '__main__':
    unittest.main()
