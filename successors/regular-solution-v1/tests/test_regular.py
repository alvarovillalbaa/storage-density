"""Exposed algebra/domain controls; no complete registered matrix is evaluated."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model
import audit
import record

PROTOCOL = {'binodal_initial_lower': '1/4294967296', 'binodal_initial_upper': '2147483647/4294967296',
    'maximum_bisections': 48, 'binodal_width_max': '1/1099511627776'}


class Regular(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p = model.profile(Q(5, 2), PROTOCOL)

    def test_log_one(self): self.assertEqual(model.log(Q(1)), [0, 0])

    def test_primary_log(self):
        with localcontext() as c:
            c.prec = 100
            for q in [Q(1, 7), Q(2), Q(9, 5)]:
                lo, hi = model.log(q); self.assertTrue(lo <= Q(audit.dec(q).ln()) <= hi)

    def test_independent_log(self):
        with localcontext() as c:
            c.prec = 100
            for q in [Q(1, 7), Q(3, 2), Q(9, 5)]:
                lo, hi = audit.independent_log(q); self.assertTrue(lo <= Q(audit.dec(q).ln()) <= hi)

    def test_log_domain(self):
        for q in [Q(0), Q(-1)]:
            with self.assertRaises(ValueError): model.log(q)

    def test_free_endpoints(self): self.assertEqual(model.free(Q(0), Q(5, 2)), model.free(Q(1), Q(5, 2))); self.assertEqual(model.free(Q(0), Q(5, 2)), [0, 0])

    def test_free_symmetry(self): self.assertEqual(model.free(Q(1, 7), Q(5, 2)), model.free(Q(6, 7), Q(5, 2)))

    def test_half_potential(self): self.assertEqual(model.mu(Q(1, 2), Q(5, 2)), [0, 0])

    def test_potential_endpoint_refusal(self):
        for x in [Q(0), Q(1)]:
            with self.assertRaises(ValueError): model.mu(x, Q(1))

    def test_critical_convex(self): self.assertEqual(model.profile(Q(2), PROTOCOL)['status'], 'CONVEX_HOMOGENEOUS')

    def test_offcenter_root(self):
        a, b = self.p['binodal']; self.assertEqual(b, [1-a[1], 1-a[0]])
        self.assertTrue(0 < a[0] < a[1] < Q(1, 2))

    def test_independent_root(self):
        own = audit.reference_root(Q(5, 2)); a = self.p['binodal'][0]; self.assertTrue(a[0] <= own[0] <= own[1] <= a[1])

    def test_global_gap_at_center(self):
        s = model.state(Q(1, 2), self.p); self.assertEqual(s['gap_status'], 'POSITIVE'); self.assertEqual(s['equilibrium_mu'], [0, 0])
        self.assertEqual(s['homogeneous_mu'], [0, 0]); self.assertEqual(s['curvature_status'], 'NEGATIVE')

    def test_lever_center(self): self.assertEqual(model.state(Q(1, 2), self.p)['alpha_fraction'], [Q(1, 2)]*2)

    def test_lever_conservation(self):
        s = model.state(Q(1, 3), self.p); self.assertEqual(s['location'], 'TWO_PHASE_LEVER_RULE')
        self.assertTrue(all(c['composition_residual'] == 0 for c in s['lever_endpoint_checks']))

    def test_same_plateau_work_zero(self): self.assertEqual(model.work(Q(1, 3), Q(2, 3), self.p)['equilibrium_shape_work'], [0, 0])

    def test_full_symmetric_work_zero(self):
        w = model.work(Q(0), Q(1), self.p)
        for k in ['homogeneous_shape_work', 'equilibrium_shape_work', 'equilibrium_minus_homogeneous']: self.assertEqual(w[k], [0, 0])

    def test_convex_work_change_zero(self): self.assertEqual(model.work(Q(1, 7), Q(1, 3), model.profile(Q(1), PROTOCOL))['equilibrium_minus_homogeneous'], [0, 0])

    def test_work_orientation(self):
        a = model.work(Q(1, 100), Q(1, 2), self.p); b = model.work(Q(1, 2), Q(99, 100), self.p)
        self.assertEqual(a['change_status'], 'POSITIVE'); self.assertEqual(b['change_status'], 'NEGATIVE')

    def test_work_domain(self):
        with self.assertRaises(ValueError): model.work(Q(1), Q(0), self.p)

    def test_spinodal_curvature(self):
        for spin in self.p['spinodal']:
            lo, hi = spin
            vals = [1/(x*(1-x))-5 for x in [lo, hi]]; self.assertTrue(min(vals) <= 0 <= max(vals))

    def test_sqrt_bounds(self):
        lo, hi = model.sqrt_interval(Q(2)); self.assertTrue(lo*lo <= 2 <= hi*hi)

    def test_negative_interaction_refusal(self):
        with self.assertRaises(ValueError): model.free(Q(1, 3), Q(-1))

    def test_grid_count(self):
        xs = model.compositions({'composition_grid': {'uniform_denominator': 10, 'integer_numerators': [1, 9], 'additional': ['1/100', '99/100']}})
        self.assertEqual(len(xs), 11)

    def test_exact_record(self):
        import json
        x = {'a': Q(13, 17)}; self.assertEqual(record.unpack(json.loads(record.encoded(x))), x)


if __name__ == '__main__': unittest.main()
