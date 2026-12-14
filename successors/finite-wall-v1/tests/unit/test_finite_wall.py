"""T1 exact arithmetic and T2 authored finite-interface controls, no observations."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE))
import record
import kernel
import audit


class FiniteWallControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = record.source()

    def setUp(self):
        self.nodes = [(Q(2), Q(2))]*17
        self.N, self.q = 8, Q(1, 4)
        self.profile = {'w': '201/100', 'a': ['9/20', '9/20'], 'minimum': list(map(str, kernel.free(Q(9, 20), Q(201, 100))))}
        f, minimum = kernel.free(Q(19, 40), Q(201, 100)), tuple(map(Q, self.profile['minimum']))
        self.eta = (f[0]-minimum[1])/2, (f[1]-minimum[0])/2

    def test_exact_constant_zero_depth_width(self):
        width, cells = kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, self.q, (Q(0), Q(0)))
        self.assertEqual(width, (Q(1, 4), Q(1, 4)))
        self.assertEqual(cells, 4)

    def test_exact_constant_shifted_width(self):
        pair, _ = kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, self.q, (Q(1, 2), Q(1, 2)))
        self.assertLessEqual(12*pair[0]**2, 1)
        self.assertGreaterEqual(12*pair[1]**2, 1)
        self.assertGreater(pair[0], Q(1, 4))

    def test_independent_constant_shifted_width(self):
        primary, _ = kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, self.q, (Q(1, 2), Q(1, 2)))
        inner = audit.integrate(self.nodes, (Q(1), Q(1)), self.N, self.q, (Q(1, 2), Q(1, 2)), record.arithmetic())
        self.assertEqual(audit.compare(primary, inner), 1)

    def test_whole_cell_convex_lower_upper(self):
        nodes = [(Q(2)-Q(i, 32)**2, Q(2)-Q(i, 32)**2) for i in range(17)]
        a, _ = kernel.shifted_width(nodes, (Q(1), Q(1)), 8, self.q, (Q(0), Q(0)))
        self.assertLess(a[0], a[1])

    def test_strict_monotone_depth_inflation(self):
        boxes = [kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, self.q, (e, e))[0] for e in [Q(0), Q(1, 4), Q(1, 2), Q(1)]]
        self.assertTrue(all(a[1] < b[0] for a, b in zip(boxes, boxes[1:])))

    def test_positive_root_bounds_by_squaring(self):
        lo, hi = kernel.root((Q(2), Q(3)))
        self.assertLessEqual(lo*lo, 2)
        self.assertGreaterEqual(hi*hi, 3)

    def test_zero_root_exact(self):
        self.assertEqual(kernel.root((Q(0), Q(0))), (Q(0), Q(0)))

    def test_negative_root_refused(self):
        with self.assertRaises(AssertionError):
            kernel.root((Q(-1), Q(1)))

    def test_nonpositive_denominator_refused(self):
        with self.assertRaises(AssertionError):
            kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, self.q, (Q(2), Q(2)))

    def test_incomplete_tape_refused(self):
        with self.assertRaises(AssertionError):
            kernel.shifted_width(self.nodes[:-1], (Q(1), Q(1)), self.N, self.q, (Q(0), Q(0)))

    def test_unaligned_quantile_refused(self):
        with self.assertRaises(AssertionError):
            kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, Q(1, 7), (Q(0), Q(0)))

    def test_endpoint_quantile_refused(self):
        with self.assertRaises(AssertionError):
            kernel.shifted_width(self.nodes, (Q(1), Q(1)), self.N, Q(0), (Q(0), Q(0)))

    def test_signed_endpoint_bracket(self):
        ep = kernel.endpoint(self.profile, self.eta, self.q, Q(1, 10**12))
        a, b = ep['lower_composition']
        self.assertLessEqual(b-a, Q(1, 10**12))
        self.assertLess(ep['left_residual'][1], 0)
        self.assertGreater(ep['right_residual'][0], 0)

    def test_independent_endpoint_signs(self):
        ep = kernel.endpoint(self.profile, self.eta, self.q, Q(1, 10**12))
        num = record.arithmetic()
        minimum = num.free(Q(9, 20), Q(201, 100))
        f = num.free(Q(19, 40), Q(201, 100))
        eta = (f[0]-minimum[1])/2, (f[1]-minimum[0])/2
        self.assertEqual(audit.endpoint_check(record.pack(ep), self.profile, minimum, eta, self.q, Q(1, 10**12), num), record.pack(ep))

    def test_zero_depth_not_finite_endpoint(self):
        with self.assertRaises(AssertionError):
            kernel.endpoint(self.profile, (Q(0), Q(0)), self.q, Q(1, 10**12))

    def test_false_endpoint_residual_refused(self):
        ep = record.pack(kernel.endpoint(self.profile, self.eta, self.q, Q(1, 10**12)))
        ep['left_residual'] = ['0', '0']
        with self.assertRaises(AssertionError):
            audit.endpoint_check(ep, self.profile, record.arithmetic().free(Q(9, 20), Q(201, 100)), self.eta, self.q, Q(1, 10**12), record.arithmetic())

    def test_optimizer_promotion_refused(self):
        ep = record.pack(kernel.endpoint(self.profile, self.eta, self.q, Q(1, 10**12)))
        ep['global_minimum_claimed'] = True
        with self.assertRaises(AssertionError):
            audit.endpoint_check(ep, self.profile, record.arithmetic().free(Q(9, 20), Q(201, 100)), self.eta, self.q, Q(1, 10**12), record.arithmetic())

    def test_source_no_orbit_preserved(self):
        card = {'id': 'authored', 'w': '1', 'delta': '1/4', 'status': 'NO_SYMMETRIC_MONOTONE_ORBIT'}
        joined = kernel.join(card, None, None, self.q, {})
        self.assertEqual(joined['status'], 'NO_SOURCE_FINITE_ORBIT')
        self.assertIsNone(joined['depth_to_quantile_ratio'])

    def test_source_non_crossing_preserved(self):
        card = {'id': 'authored', 'w': '201/100', 'delta': '1/256', 'status': 'STATIONARY_BRANCH'}
        joined = kernel.join(card, self.profile, None, self.q, {})
        self.assertEqual(joined['status'], 'SOURCE_ORBIT_DOES_NOT_CROSS_BULK_QUANTILES')

    def test_source_interval_membership_remains_unresolved(self):
        profile = copy.deepcopy(self.profile)
        profile['a'] = ['2/5', '49/100']
        card = {'id': 'authored', 'w': '201/100', 'delta': '1/32', 'status': 'STATIONARY_BRANCH'}
        self.assertEqual(kernel.join(card, profile, None, self.q, {})['status'], 'UNRESOLVED_QUANTILE_MEMBERSHIP')

    def test_universal_error_gate_exact(self):
        error = Q(1, 100)
        rho = 1-(1+error)**-2
        self.assertEqual(1/(1-rho), (1+error)**2)

    def test_report_rounding_contains_independent_log(self):
        for c in [Q(1, 100), Q(1, 4), Q(1, 2)]:
            outer = kernel.out(kernel.free(c, Q(3)))
            self.assertEqual(audit.compare(outer, record.arithmetic().free(c, Q(3))), 1)

    def test_raw_log_intervals_overlap_without_precision_order_claim(self):
        for c in [Q(1, 100), Q(1, 4), Q(1, 2)]:
            primary = kernel.free(c, Q(3))
            independent = record.arithmetic().free(c, Q(3))
            self.assertLessEqual(max(primary[0], independent[0]), min(primary[1], independent[1]))

    def test_forged_interval_refused(self):
        with self.assertRaises(AssertionError):
            audit.compare(['1', '1'], (Q(2), Q(3)))

    def test_missing_record_field_refused(self):
        with self.assertRaises(AssertionError):
            audit.compare({}, {'physical_validation': False})

    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')

    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":NaN}')

    def test_path_escape_refused(self):
        with self.assertRaises(AssertionError):
            record.child(STAGE, '../interface-profile-v1/protocol.json')

    def test_parent_identity_refused(self):
        with patch.object(record, 'sha', return_value='0'*64), self.assertRaises(AssertionError):
            record.source()

    def test_full_parent_pin_lengths(self):
        self.assertEqual(len(record.PINS), 6)
        self.assertTrue(all(len(x) == 64 and int(x, 16) >= 0 for x in record.PINS.values()))

    def test_complete_fixed_dimensions(self):
        p = record.load(STAGE/'protocol.json')
        self.assertEqual(4*len(p['quantiles'])*len(p['depth_fractions']), 60)
        self.assertEqual(42*len(p['quantiles']), 126)

    def test_complete_source_admission(self):
        profiles, nodes, wall, branch, reflection, states = self.sources
        self.assertEqual((len(profiles), len(branch['cards']), len(states['views']), len(states['source_states'])), (4, 42, 147, 1470))
        self.assertEqual(sum(len(v) for v in nodes.values()), 8196)
        self.assertEqual(wall['status'], reflection['status'])

    def test_selected_exposed_depth_role(self):
        profiles, nodes, wall, _, _, _ = self.sources
        profile, _ = kernel.refine(profiles[0])
        old = next(x for x in wall['widths'] if x['profile_id'] == profile['w'] and x['q'] == '1/16')
        result = kernel.role(profile, nodes[profile['w']], old, Q(1, 16), Q(9, 10), record.load(STAGE/'protocol.json'))
        self.assertEqual(result['status'], 'FINITE_NEUMANN_STATIONARY_WIDTH')
        self.assertTrue(result['numeric_strict_inflation'])

    def test_selected_old_crossing_uses_source_b(self):
        profiles, nodes, _, branch, _, _ = self.sources
        profile, _ = kernel.refine(next(x for x in profiles if x['w'] == '6'))
        card = next(x for x in branch['cards'] if x['w'] == '6' and x['delta'] == '7/16')
        result = kernel.join(card, profile, nodes['6'], Q(1, 16), record.load(STAGE/'protocol.json'))
        self.assertEqual(result['status'], 'SOURCE_ORBIT_CROSSES_BULK_QUANTILES')
        self.assertEqual(result['old_fundamental_b_interval'], card['b'])

    def test_bulk_root_refinement_keeps_old_certificate(self):
        profile, cert = kernel.refine(self.sources[0][0])
        a, b = cert['refined_a']
        self.assertLessEqual(b-a, Q(1, 2**96))
        self.assertEqual(profile['minimum'], cert['minimum'])
        self.assertEqual(cert['source_a'], self.sources[0][0]['a'])

    def test_exact_quantile_boundary_not_promoted_to_strict_crossing(self):
        card = {'id': 'authored', 'w': '201/100', 'delta': '1/40', 'status': 'STATIONARY_BRANCH'}
        self.assertEqual(kernel.join(card, self.profile, None, self.q, {})['status'], 'UNRESOLVED_QUANTILE_MEMBERSHIP')

    def test_selected_refinement_independent_minimum_and_nodes(self):
        profile, _ = kernel.refine(self.sources[0][0])
        num = record.arithmetic()
        minimum = num.certify_source(profile)
        carried = self.sources[1][profile['w']]
        for j in [128, 1024, 2048]:
            self.assertEqual(audit.compare(carried[j], num.node(profile, Q(j, 2048), minimum)), 1)

    def test_selected_actual_finite_endpoint_independently_signed(self):
        profile, _ = kernel.refine(self.sources[0][0])
        num = record.arithmetic()
        minimum = num.certify_source(profile)
        g = num.node(profile, Q(1, 8), minimum)
        eta = Q(9, 10)*g[0]**2/2, Q(9, 10)*g[1]**2/2
        primary_Wq = kernel.quantile_potential(profile, Q(1, 16))
        primary_eta = tuple(Q(9, 10)*v for v in primary_Wq)
        ep = kernel.endpoint(profile, primary_eta, Q(1, 16), Q(1, 10**12))
        self.assertEqual(audit.endpoint_check(record.pack(ep), profile, minimum, eta, Q(1, 16), Q(1, 10**12), num), record.pack(ep))


if __name__ == '__main__':
    unittest.main()
