"""T1 exact identities and T2 authored/source-backed period controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE))
import record
import kernel
import independent as ind
import audit


class FiniteScaleControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = record.load(STAGE/'protocol.json')
        cls.sources = record.source()
        cls.selected = None

    @classmethod
    def source_control(cls):
        if cls.selected is None:
            source = next(x for x in cls.sources[0]['roles'] if x['w'] == '6' and x['q'] == '1/16' and x['rho'] == '1/100')
            delta = tuple(map(Q, source['endpoint']['amplitude_interval']))
            constants, leaves, J = kernel.integrate(Q(6), delta, cls.p)
            print(record.encoded({'T2_exposed_source_period_cells': len(leaves), 'complete_67_job_matrix_executed': False}).decode(), end='', flush=True)
            cls.selected = source, delta, constants, leaves, J
        return cls.selected

    def test_analytic_zero_amplitude_period(self):
        _, leaves, J = kernel.integrate(Q(4), (Q(0), Q(0)), self.p)
        self.assertEqual(len(leaves), 16)
        self.assertLessEqual(2*J[0]**2, 1)
        self.assertGreaterEqual(2*J[1]**2, 1)
        b = kernel.scale(Q(4), J)['b']
        self.assertLessEqual(b[0], 4)
        self.assertGreaterEqual(b[1], 4)

    def test_sine_exact_endpoints(self):
        self.assertEqual(kernel.angle(Q(0)), (0, 0))
        self.assertEqual(kernel.angle(Q(1)), (1, 1))
        self.assertEqual(ind.angle(Q(1)), (1, 1))

    def test_sine_complement_identity(self):
        for x in [Q(1, 8), Q(1, 4), Q(1, 2)]:
            a, b = kernel.angle(x), kernel.angle(1-x)
            self.assertLessEqual(a[0]+b[0], 1)
            self.assertGreaterEqual(a[1]+b[1], 1)

    def test_independent_sine_containment(self):
        for x in [Q(1, 32), Q(1, 4), Q(7, 8), 1-Q(1, 2**20)]:
            self.assertEqual(audit.compare(kernel.angle(x), ind.angle(x)), 1)

    def test_zero_denominator_amplitude_limit(self):
        for v in [Q(0), Q(1, 2), Q(1)]:
            self.assertEqual(kernel.point_D(Q(4), Q(0), v), (2, 2))

    def test_endpoint_quotient_limit(self):
        self.assertEqual(kernel.point_D(Q(4), Q(1, 4), Q(1)), kernel.K(Q(4), Q(1, 4)))

    def test_near_endpoint_mean_bound(self):
        v = 1-Q(1, 2**60)
        outer = kernel.point_D(Q(4), Q(1, 4), v)
        self.assertEqual(audit.compare(outer, ind.point_D(Q(4), Q(1, 4), v)), 1)

    def test_entropy_series_denominator_control(self):
        w, d, v = Q(4), Q(1, 4), Q(1, 2)
        r = 4*d*d
        terms = sum((2*r**j*sum((v**k for k in range(j+1)), Q(0))/((j+1)*(2*j+1)) for j in range(1, 97)), Q(0))
        outer = kernel.point_D(w, d, v)
        self.assertLessEqual(outer[0], w-2-terms)
        self.assertGreaterEqual(outer[1], w-2-terms)

    def test_derivative_series_control(self):
        r = Q(1, 4)
        c = kernel.coefficients(Q(4), (Q(1, 4), Q(1, 4)))
        a = sum((j*r**j/(2*j+1) for j in range(1, 97)), Q(0))
        b = Q(2, 3)*sum((j*(j-1)*r**j/(2*j+1) for j in range(2, 97)), Q(0))
        self.assertLessEqual(c['a'][0], a)
        self.assertGreaterEqual(c['a'][1], a)
        self.assertLessEqual(c['b'][0], b)
        self.assertGreaterEqual(c['b'][1], b)

    def test_independent_denominator(self):
        for x in [Q(0), Q(1, 4), Q(1, 2), Q(7, 8), Q(1)]:
            self.assertEqual(audit.compare(kernel.D(Q(4), (Q(1, 4), Q(1, 4)), x), ind.D(Q(4), (Q(1, 4), Q(1, 4)), x)), 1)

    def test_interval_amplitude_contains_endpoints(self):
        delta = Q(2499, 10000), Q(2501, 10000)
        outer = kernel.D(Q(4), delta, Q(3, 4))
        for d in delta:
            inner = ind.D(Q(4), (d, d), Q(3, 4))
            self.assertEqual(audit.compare(outer, inner), 1)

    def test_invalid_amplitude_refused(self):
        with self.assertRaises(AssertionError):
            kernel.coefficients(Q(4), (Q(1, 4), Q(1, 2)))

    def test_non_orbit_amplitude_refused(self):
        with self.assertRaises(AssertionError):
            kernel.coefficients(Q(3), (Q(49, 100), Q(49, 100)))

    def test_invalid_angle_refused(self):
        with self.assertRaises(AssertionError):
            kernel.angle(Q(2))

    def test_whole_cell_independent_bound(self):
        d = Q(1, 4), Q(1, 4)
        c, ci = kernel.coefficients(Q(4), d), ind.coefficients(Q(4), d)
        outer = kernel.leaf(Q(4), d, c, Q(3, 4), Q(13, 16))
        self.assertEqual(audit.compare(outer, ind.leaf(Q(4), d, ci, Q(3, 4), Q(13, 16))), 1)

    def test_midpoint_remainder_sharp_quadratic(self):
        rectangle, error, integral = Q(1, 4), Q(2, 24), Q(1, 3)
        self.assertEqual(rectangle+error, integral)
        self.assertLessEqual(rectangle-error, integral)

    def test_depth_cap_preserves_refusal(self):
        p = dict(self.p, maximum_depth=0)
        with patch.object(kernel, 'leaf', return_value=(Q(0), Q(1))), self.assertRaises(AssertionError):
            kernel.integrate(Q(4), (Q(0), Q(0)), p)

    def test_cell_cap_preserves_refusal(self):
        p = dict(self.p, maximum_cells_per_job=16)
        with patch.object(kernel, 'leaf', return_value=(Q(0), Q(1))), self.assertRaises(AssertionError):
            kernel.integrate(Q(4), (Q(0), Q(0)), p)

    def test_cycle_is_twice_travel(self):
        row = kernel.scale(Q(4), (Q(1), Q(1)))
        self.assertEqual(row['reflected_cycle_over_epsilon'], tuple(2*x for x in row['travel_integral']))

    def test_stiffness_identity_without_pi(self):
        row = kernel.scale(Q(4), (Q(2), Q(2)))
        self.assertEqual(row['b'], (Q(1, 2), Q(1, 2)))

    def test_reflection_gate_equality_included(self):
        row = kernel.scale(Q(6), (Q(1), Q(1)))
        self.assertEqual(row['b'], (Q(2), Q(2)))
        self.assertEqual(row['reflection_gate'], Q(2))
        self.assertEqual(row['global_status'], 'GLOBAL_MINIMUM_BY_REFLECTION')

    def test_below_gate_does_not_refute_globality(self):
        row = kernel.scale(Q(4), (Q(2), Q(2)))
        self.assertEqual(row['global_status'], 'BELOW_REFLECTION_GATE_CLASS_ONLY')

    def test_gate_straddle_remains_unresolved(self):
        row = kernel.scale(Q(4), (Q(1), Q(2)))
        self.assertEqual(row['global_status'], 'UNRESOLVED_REFLECTION_GATE')

    def test_unit_width_and_symmetric_coordinates(self):
        scales = kernel.scale(Q(4), (Q(2), Q(2)))
        source = {'width_over_epsilon': ['1', '1'], 'finite_to_wall_width_ratio': ['1', '2']}
        result = kernel.finite_width(source, scales, self.p)
        self.assertTrue(0 < result['unit_domain_width'][0] <= result['unit_domain_width'][1] < 1)
        self.assertLess(result['left_quantile_position'][1], Q(1, 2))
        self.assertGreater(result['right_quantile_position'][0], Q(1, 2))

    def test_out_of_domain_width_refused(self):
        scales = kernel.scale(Q(4), (Q(2), Q(2)))
        source = {'width_over_epsilon': ['100', '100'], 'finite_to_wall_width_ratio': ['1', '2']}
        with self.assertRaises(AssertionError):
            kernel.finite_width(source, scales, self.p)

    def test_complete_source_cohort(self):
        parent, branch, _, states = self.sources
        self.assertEqual((len(parent['roles']), len(branch['cards']), len(states['views']), len(states['source_states'])), (60, 42, 147, 1470))
        self.assertEqual(sum(bool(x['replications']) for x in branch['cards']), 19)

    def test_selected_exposed_period_control(self):
        source, _, _, leaves, J = self.source_control()
        self.assertTrue(0 < J[0] <= J[1])
        self.assertLessEqual((J[1]-J[0])/J[0], Q(1, 100000))
        self.assertTrue(16 <= len(leaves) <= self.p['maximum_cells_per_job'])
        self.assertEqual(source['rho'], '1/100')

    def test_selected_full_independent_cell_control(self):
        source, delta, c, leaves, J = self.source_control()
        job_id = 'T2:exposed-source-period'
        row = record.pack({'job_id': job_id, 'w': '6', 'delta': delta, 'source_sha256': record.digest(source),
            'constants': c, 'leaves': len(leaves), 'upper_linear_threshold_strict_by_theory': True, **kernel.scale(Q(6), J)})
        tape = record.pack({'job_id': job_id, 'leaves': leaves})
        _, count = audit.job_check(row, tape, job_id, Q(6), delta, source, self.p, {})
        self.assertEqual(count, len(leaves))

    def test_missing_record_field_refused(self):
        with self.assertRaises(AssertionError):
            audit.compare({}, {'physical_validation': False})

    def test_forged_interval_refused(self):
        with self.assertRaises(AssertionError):
            audit.compare(['0', '0'], (Q(1), Q(2)))

    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')

    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":NaN}')

    def test_path_escape_refused(self):
        with self.assertRaises(AssertionError):
            record.child(STAGE, '../finite-wall-v1/protocol.json')

    def test_wrong_parent_pin_refused(self):
        with patch.object(record, 'sha', return_value='0'*64), self.assertRaises(AssertionError):
            record.source()

    def test_parent_pins_complete(self):
        self.assertEqual(len(record.PINS), 3)
        self.assertTrue(all(len(v) == 64 and int(v, 16) >= 0 for v in record.PINS.values()))

    def test_independent_cell_rounding_is_outward(self):
        pair = Q(1, 3), Q(2, 3)
        rounded = ind.outward(pair)
        self.assertLessEqual(rounded[0], pair[0])
        self.assertGreaterEqual(rounded[1], pair[1])
        self.assertLess(rounded[1]-rounded[0]-(pair[1]-pair[0]), Q(2, 2**160))

    def test_cached_pi_pair_is_unchanged(self):
        self.assertEqual(ind.pi(), record.integer().pi())

    def test_independent_intermediate_denominators_are_bounded(self):
        for pair in [ind.K(Q(4), Q(1, 4)), ind.point_D(Q(4), Q(1, 4), Q(1, 2))]:
            self.assertTrue(all(x.denominator & (x.denominator-1) == 0 and x.denominator <= 2**160 for x in pair))

    def test_local_derivatives_bound_positive_series(self):
        w, d, v = Q(4), Q(1, 4), Q(1, 2)
        c = kernel.coefficients(w, (d, d))
        a, b = kernel.local_derivatives(w, d, v, kernel.point_D(w, d, v)[0], c)
        r = 4*d*d
        first = second = Q(0)
        for j in range(1, 65):
            coefficient = 2*r**j/((j+1)*(2*j+1))
            first += coefficient*sum((k*v**(k-1) for k in range(1, j+1)), Q(0))
            second += coefficient*sum((k*(k-1)*v**(k-2) for k in range(2, j+1)), Q(0))
        tail_a = r**65/(2*(1-r))
        tail_b = r**65*(65-64*r)/(3*(1-r)**2)
        self.assertGreaterEqual(a, first+tail_a)
        self.assertGreaterEqual(b, second+tail_b)
        self.assertLess(a, c['a'][1])
        self.assertLess(b, c['b'][1])

    def test_local_derivative_endpoint_fallback(self):
        c = kernel.coefficients(Q(4), (Q(1, 4), Q(1, 4)))
        self.assertEqual(kernel.local_derivatives(Q(4), Q(1, 4), Q(1), c['K_min'][0], c), (c['a'][1], c['b'][1]))


if __name__ == '__main__':
    unittest.main()
