"""T1/T2 authored logistic walls,convex quadrature and source-admission controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import kernel
import audit
import record


class InterfaceControls(unittest.TestCase):
    data_tier = 'T2 authored rational/logistic controls and retained source metadata;no source-width census'

    @staticmethod
    def logistic_nodes(N):
        return [(Q(i, 2*N)/2*(1-Q(i, 2*N)/2),)*2 for i in range(2*N+1)]

    def test_reciprocal_contains_exact_interval(self):
        a = kernel.inverse((Q(3), Q(7)))
        self.assertTrue(a[0] <= Q(1, 7) <= Q(1, 3) <= a[1])

    def test_zero_reciprocal_refused(self):
        with self.assertRaises(ValueError):
            kernel.inverse((Q(0), Q(1)))

    def test_negative_reciprocal_refused(self):
        with self.assertRaises(ValueError):
            kernel.inverse((Q(-1), Q(1)))

    def test_reversed_reciprocal_refused(self):
        with self.assertRaises(ValueError):
            kernel.inverse((Q(2), Q(1)))

    def test_constant_integrand_width(self):
        value, cells = kernel.width([(Q(2), Q(2))]*17, (Q(1), Q(1)), 8, Q(1, 4))
        self.assertEqual(value, (Q(1, 4), Q(1, 4)))
        self.assertEqual(cells, 4)

    def test_full_width_factor_from_half_tape(self):
        value, cells = kernel.width([(Q(1), Q(1))]*17, (Q(1), Q(1)), 8, Q(1, 8))
        self.assertEqual(value, (Q(3, 4), Q(3, 4)))

    def test_logistic_width_matches_exact_integral(self):
        interval, cells = kernel.width(self.logistic_nodes(64), (Q(1), Q(1)), 64, Q(1, 4))
        exact = record.arithmetic().logarithm(Q(3))
        self.assertTrue(interval[0] <= 2*exact[0] <= 2*exact[1] <= interval[1])

    def test_all_authored_logistic_quantiles(self):
        for q in [Q(1, 16), Q(1, 8), Q(1, 4)]:
            with self.subTest(q=q):
                interval, cells = kernel.width(self.logistic_nodes(64), (Q(1), Q(1)), 64, q)
                exact = record.arithmetic().logarithm((1-q)/q)
                self.assertTrue(interval[0] <= 2*exact[0] <= 2*exact[1] <= interval[1])

    def test_secondary_quadrature_is_contained(self):
        nodes = self.logistic_nodes(64)
        outer, count = kernel.width(nodes, (Q(1), Q(1)), 64, Q(1, 8))
        inner = audit.quadrature(nodes, (Q(1), Q(1)), 64, Q(1, 8))
        self.assertEqual(audit.compare(record.pack(outer), inner), 1)

    def test_wider_quantile_span_is_strictly_wider(self):
        nodes = self.logistic_nodes(64)
        a, _ = kernel.width(nodes, (Q(1), Q(1)), 64, Q(1, 16))
        b, _ = kernel.width(nodes, (Q(1), Q(1)), 64, Q(1, 4))
        self.assertGreater(a[0], b[1])

    def test_pure_phase_width_not_finite(self):
        with self.assertRaises(ValueError):
            kernel.width(self.logistic_nodes(8), (Q(1), Q(1)), 8, Q(0))

    def test_center_quantile_refused(self):
        with self.assertRaises(ValueError):
            kernel.width(self.logistic_nodes(8), (Q(1), Q(1)), 8, Q(1, 2))

    def test_negative_quantile_refused(self):
        with self.assertRaises(ValueError):
            kernel.width(self.logistic_nodes(8), (Q(1), Q(1)), 8, Q(-1, 8))

    def test_unaligned_quantile_refused(self):
        with self.assertRaises(ValueError):
            kernel.width(self.logistic_nodes(8), (Q(1), Q(1)), 8, Q(1, 10))

    def test_incomplete_tape_refused(self):
        with self.assertRaises(ValueError):
            kernel.width(self.logistic_nodes(8)[:-1], (Q(1), Q(1)), 8, Q(1, 4))

    def test_empty_cell_domain_refused(self):
        with self.assertRaises(ValueError):
            kernel.width([(Q(1), Q(1))], (Q(1), Q(1)), 0, Q(1, 4))

    def test_nonpositive_used_node_refused(self):
        nodes = self.logistic_nodes(8)
        nodes[8] = (Q(0), Q(0))
        with self.assertRaises(ValueError):
            kernel.width(nodes, (Q(1), Q(1)), 8, Q(1, 4))

    def test_strict_well_curvature(self):
        value = kernel.curvature((Q(1, 8), Q(1, 8)), Q(3))
        self.assertTrue(value[0] <= Q(22, 7) <= value[1])

    def test_nonpositive_well_curvature_refused(self):
        with self.assertRaises(ValueError):
            kernel.curvature((Q(1, 4), Q(1, 4)), Q(3))

    def test_non_distinct_center_well_refused(self):
        with self.assertRaises(ValueError):
            kernel.curvature((Q(1, 2), Q(1, 2)), Q(3))

    def test_subcritical_interaction_refused(self):
        with self.assertRaises(ValueError):
            kernel.curvature((Q(1, 8), Q(1, 8)), Q(2))

    def test_curvature_interval_direction(self):
        outer = kernel.curvature((Q(1, 16), Q(1, 8)), Q(3))
        for c in [Q(1, 16), Q(3, 32), Q(1, 8)]:
            self.assertTrue(outer[0] <= 1/(c*(1-c))-6 <= outer[1])

    def test_root_interval_squaring(self):
        a, b = kernel.sqrt_pair((Q(2), Q(3)))
        self.assertTrue(a*a <= 2 <= 3 <= b*b)

    def test_negative_root_refused(self):
        with self.assertRaises(ValueError):
            kernel.sqrt_pair((Q(-1), Q(2)))

    def test_concentration_reflection(self):
        a = (Q(1, 8), Q(129, 1024))
        lower = kernel.concentration(a, Q(1, 8))
        upper = kernel.concentration(a, Q(7, 8))
        self.assertEqual(lower, (1-upper[1], 1-upper[0]))

    def test_exact_center_composition(self):
        self.assertEqual(kernel.concentration((Q(1, 8), Q(1, 4)), Q(1, 2)), (Q(1, 2), Q(1, 2)))

    def test_invalid_composition_fraction_refused(self):
        with self.assertRaises(ValueError):
            kernel.concentration((Q(1, 8), Q(1, 8)), Q(2))

    def test_logistic_first_integral_and_stationarity(self):
        for c in [Q(1, 8), Q(1, 4), Q(1, 3)]:
            g, gp = c*(1-c), 1-2*c
            W = c*c*(1-c)**2/2
            self.assertEqual(g*g/2, W)
            self.assertEqual(g*gp, c*(1-c)*(1-2*c))

    def test_energy_width_scaling(self):
        J, I = Q(1, 6), Q(3)
        for epsilon in [Q(1, 8), Q(1, 4), Q(1, 2)]:
            energy, width = epsilon*J, epsilon*I
            self.assertEqual(energy*width/epsilon**2, J*I)

    def test_false_interval_refused(self):
        with self.assertRaises(ValueError):
            audit.compare(['0', '0'], (Q(1), Q(2)))

    def test_extra_claim_refused(self):
        with self.assertRaises(ValueError):
            audit.compare({'wall': True, 'physical': True}, {'wall': True})

    def test_boolean_promotion_refused(self):
        with self.assertRaises(ValueError):
            audit.compare(1, True)

    def test_actual_source_metadata_admission(self):
        data = record.source_metadata()
        self.assertEqual(len(data['profiles']), 4)
        self.assertTrue(all(len(pin) == 64 for pin in record.PINS.values()))

    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')

    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":NaN}')


if __name__ == '__main__':
    unittest.main()
