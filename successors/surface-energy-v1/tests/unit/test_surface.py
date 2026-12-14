"""Authored controls for integrals and inequalities; no complete new matrix."""
import copy
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def fake():
    view = {'view_id': 'authored', 'width_cap_lower': '1', 'recovery_coefficient_upper': '10'}
    profile = {'barrier': ['1/10', '1/10'], 'd': ['1/2', '1/2'], 'J': ['3/10', '3/10'], 'truncated_J': {'8': ['1/5', '1/5']}}
    return view, profile


class Controls(unittest.TestCase):
    def test_01_log_one_exact(self):
        self.assertEqual(audit.logarithm(Q(1)), (0, 0))

    def test_02_log_two(self):
        a, b = audit.logarithm(Q(2))
        with localcontext() as c:
            c.prec = 90
            value = Decimal(2).ln()
        self.assertLessEqual(a, Q(value))
        self.assertGreaterEqual(b, Q(value))

    def test_03_log_reciprocal(self):
        a, b = audit.logarithm(Q(7, 3)), audit.logarithm(Q(3, 7))
        self.assertLessEqual(a[0]+b[0], 0)
        self.assertGreaterEqual(a[1]+b[1], 0)

    def test_04_log_binary_range(self):
        for q in [Q(1, 1024), Q(3, 2), Q(512)]:
            a, b = audit.logarithm(q)
            with localcontext() as c:
                c.prec = 90
                x = (Decimal(q.numerator)/Decimal(q.denominator)).ln()
            self.assertLessEqual(a, Q(x))
            self.assertGreaterEqual(b, Q(x))

    def test_05_log_domain(self):
        with self.assertRaises(AssertionError):
            audit.logarithm(Q(0))

    def test_06_integer_square_roots(self):
        for q in [Q(0), Q(1), Q(2), Q(1, 3), Q(10000)]:
            a, b = audit.root(q)
            self.assertLessEqual(a*a, q)
            self.assertGreaterEqual(b*b, q)
            self.assertLessEqual(b-a, Q(1, audit.SCALE))

    def test_07_root_domain(self):
        with self.assertRaises(AssertionError):
            audit.root(Q(-1))

    def test_08_pi_routes(self):
        audit.inside(kernel.pi(), audit.pi())
        self.assertLess(Q(3), kernel.pi()[0])
        self.assertGreater(Q(22, 7), kernel.pi()[1])

    def test_09_free_symmetry(self):
        a, b = audit.free(Q(1, 7), Q(3)), audit.free(Q(6, 7), Q(3))
        self.assertEqual(a, b)

    def test_10_free_center(self):
        a, b = audit.free(Q(1, 2), Q(3))
        lo, hi = audit.logarithm(Q(2))
        self.assertEqual((a, b), (Q(3, 4)-hi, Q(3, 4)-lo))

    def test_11_free_endpoints(self):
        self.assertEqual(audit.free(Q(0), Q(3)), (0, 0))
        self.assertEqual(audit.free(Q(1), Q(3)), (0, 0))

    def test_12_outward_signed(self):
        a, b = kernel.outward(Q(-1, 3), Q(-1, 3))
        self.assertLessEqual(a, Q(-1, 3))
        self.assertGreaterEqual(b, Q(-1, 3))

    def test_13_affine_integral(self):
        M = 8
        nodes = [[Q(i, 2*M)]*2 for i in range(2*M+1)]
        self.assertEqual(kernel.quadrature(nodes, [Q(1), Q(1)], M), [Q(1, 2)]*2)

    def test_14_concave_quadratic_integral(self):
        M = 8
        nodes = [[2*Q(i, 2*M)-Q(i, 2*M)**2]*2 for i in range(2*M+1)]
        a, b = kernel.quadrature(nodes, [Q(1), Q(1)], M)
        self.assertLess(a, Q(2, 3))
        self.assertGreater(b, Q(2, 3))
        self.assertEqual(record.pack([a, b]), audit.integrate(record.pack(nodes), [Q(1), Q(1)], M, 0))

    def test_15_truncated_scaling(self):
        M = 8
        nodes = [[Q(1), Q(1)] for _ in range(2*M+1)]
        self.assertEqual(kernel.quadrature(nodes, [Q(3, 4)]*2, M, 2), [Q(9, 16)]*2)

    def test_16_real_source_node_control(self):
        profile = next(r for r in record.cohort()['profiles'] if r['w'] == '3')
        fa = audit.certify_source(profile)
        for t in [Q(0), Q(1, 100), Q(1, 2), Q(1)]:
            audit.inside(kernel.integrand(profile, t), audit.node(profile, t, fa))

    def test_17_finite_certificate(self):
        view, profile = fake()
        r = record.pack(kernel.finite(view, profile, 8))
        audit.finite_check(r, view, record.pack(profile), record.pack(kernel.pi()))

    def test_18_inventory_identity(self):
        a, h, mean, width = Q(1, 4), Q(3, 4), Q(2, 5), Q(1, 20)
        alpha = (h-mean)/(h-a)
        self.assertEqual(a*(alpha-width/2)+width/2+h*(1-alpha-width/2), mean)

    def test_19_avoidance_support_inequality(self):
        a, h, kappa, N = Q(1, 4), Q(3, 4), Q(2), 8
        d = h-a
        A = kappa*d/N**2
        for i in range(65):
            c = a+d/N+(1-a-d/N)*Q(i, 64)
            Wlower = kappa*min((c-a)**2, (c-h)**2)
            self.assertGreaterEqual(Wlower, A*(h-c)-A*A/(4*kappa))

    def test_20_amgm_identity(self):
        for W, eps, slope in [(Q(1, 2), Q(1, 4), Q(4)), (Q(2), Q(1, 3), Q(-7))]:
            value = W+eps*eps*slope*slope/2
            self.assertGreaterEqual(value*value, 2*W*eps*eps*slope*slope)

    def test_21_reject_false_energy_lower(self):
        self.refuse(lambda r: r.update(all_field_energy_excess_lower='1'))

    def test_22_reject_false_radical_upper(self):
        self.refuse(lambda r: r.update(regularized_trial_energy_excess_upper='0'))

    def test_23_reject_mass_or_width_forgery(self):
        self.refuse(lambda r: r.update(inventory_residual='1/10'))
        self.refuse(lambda r: r.update(transition_width_upper='2'))

    def test_24_reject_false_old_ceiling_claim(self):
        self.refuse(lambda r: r.update(old_recovery_upper_strictly_improved=False))

    def refuse(self, mutation):
        v, p = fake()
        r = record.pack(kernel.finite(v, p, 8))
        mutation(r)
        with self.assertRaises(AssertionError):
            audit.finite_check(r, v, record.pack(p), record.pack(kernel.pi()))


if __name__ == '__main__':
    unittest.main()
