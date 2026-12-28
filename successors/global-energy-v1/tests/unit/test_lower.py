"""T2 small authored controls;no full parent-profile matrix before registration."""
from fractions import Fraction as F
import itertools
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bounds
import audit


class LowerControls(unittest.TestCase):
    def test_log_one(self):
        self.assertEqual(bounds.log_bounds(F(1)), (0, 0))

    def test_log_domain(self):
        with self.assertRaises(ValueError):
            bounds.log_bounds(F(0))

    def test_log_inverse(self):
        a, b = bounds.log_bounds(F(3)), bounds.log_bounds(F(1, 3))
        self.assertLessEqual(a[0]+b[0], 0); self.assertGreaterEqual(a[1]+b[1], 0)

    def test_pi_encloses_independent_upper(self):
        a, b = bounds.pi_bounds(); self.assertLess(a, audit.pi_upper()); self.assertGreater(b, audit.pi_upper())

    def test_log_nested(self):
        a, b = bounds.log_bounds(F(7, 13)), audit.logarithm(F(7, 13))
        self.assertLessEqual(a[0], b[0]); self.assertGreaterEqual(a[1], b[1])

    def test_invalid_grid(self):
        with self.assertRaises(ValueError):
            bounds.coefficients(F(3), F(1), 4, 3, 10**12)

    def test_noncoercive_grid(self):
        self.assertIsNone(bounds.coefficients(F(3), F(1, 100), 4, 16, 10**12)[1])

    def test_coercive_coefficients(self):
        a = bounds.coefficients(F(3), F(1), 4, 16, 10**12)
        b = audit.costs(F(3), F(1), 4, 16, 10**12)
        self.assertEqual((tuple(a[0]), a[1]), b); self.assertGreater(a[1], 0)

    def test_node_symmetry(self):
        nodes = bounds.node_costs(F(3), 4, 16, 10**12)
        self.assertEqual(nodes, nodes[::-1])

    def test_zero_gradient(self):
        self.assertEqual(bounds.transform([7, -2, 5, 1], 0), [-2]*4)

    def test_single_site(self):
        self.assertEqual(bounds.transform([8], 7), [8])

    def test_negative_gradient_refused(self):
        with self.assertRaises(ValueError):
            bounds.transform([0, 1], -1)

    def test_empty_sites_refused(self):
        with self.assertRaises(ValueError):
            bounds.transform([bounds.INF]*4, 1)

    def test_adjacent_bins_zero_distance(self):
        self.assertEqual(bounds.transform([bounds.INF, 0, bounds.INF, bounds.INF], 2), [0, 0, 0, 2])

    def test_tie_and_negative_cost(self):
        self.assertEqual(bounds.transform([4, -3, -3, 4], 7), [-3]*4)

    def test_all_small_envelopes_against_enumeration(self):
        for values in itertools.product([-2, 0, 3], repeat=4):
            for a in [0, 1, 3]:
                expected = [min(values[j]+a*max(0, abs(i-j)-1)**2 for j in range(4)) for i in range(4)]
                self.assertEqual(bounds.transform(values, a), expected)

    def test_all_small_monge_against_enumeration(self):
        for values in itertools.product([-2, 0, 3], repeat=4):
            for a in [0, 1, 3]:
                expected = [min(values[j]+a*max(0, abs(i-j)-1)**2 for j in range(4)) for i in range(4)]
                self.assertEqual(audit.convolution(values, a), expected)

    def test_sparse_sites(self):
        values = [bounds.INF, 8, bounds.INF, -2, bounds.INF, 3]
        expected = [min(values[j]+5*max(0, abs(i-j)-1)**2 for j in range(6)) for i in range(6)]
        self.assertEqual(bounds.transform(values, 5), expected); self.assertEqual(audit.convolution(values, 5), expected)

    def test_bellman_matches_enumerated_paths(self):
        nodes, a, n = [-3, 1, -2, 4], 2, 3
        paths = [p for p in itertools.product(range(4), repeat=n) if 3 <= sum(p) <= 6]
        value = min(sum(nodes[j] for j in p)+sum(a*max(0, abs(j-k)-1)**2 for j, k in zip(p, p[1:])) for p in paths)
        self.assertEqual(bounds.bellman(nodes, a, n)['lower_integer'], value)

    def test_audit_matches_all_levels(self):
        self.assertEqual(bounds.bellman([-3, 1, -2, 4], 2, 3), audit.dynamic([-3, 1, -2, 4], 2, 3))

    def test_terminal_resource_endpoints_included(self):
        self.assertEqual(bounds.bellman([0, 2], 1, 2)['terminal_sum_range'], [0, 2])

    def test_signed_digest(self):
        self.assertNotEqual(bounds.digest([[-1, 2]]), bounds.digest([[1, -2]]))

    def test_constant_field_energy_bound(self):
        nodes, a = bounds.coefficients(F(3), F(1), 4, 16, 10**12)
        self.assertLessEqual(bounds.bellman(nodes, a, 4)['lower_integer'], 0)

    def test_bellman_domain(self):
        with self.assertRaises(ValueError):
            bounds.bellman([0, 1, 2], 1, 4)


if __name__ == '__main__':
    unittest.main()
