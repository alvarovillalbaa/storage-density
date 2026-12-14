"""T2 analytic K-ratio fixtures,not registered fluid/source conditions."""
import unittest
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import binary as b
import reference as r


class BinaryTests(unittest.TestCase):
    def branch(self,x,dense):
        return {'ln_phi':[D(0),D(5).ln() if dense else D(0),D('.5').ln() if dense else D(0)]}
    def test_newton_analytic_fixture(self):
        a=b.solve(self.branch,['0.04','0.6']);self.assertAlmostEqual(D(a['liquid_O2_fraction']),D(1)/9,places=25);self.assertAlmostEqual(D(a['vapor_O2_fraction']),D(5)/9,places=25)
    def test_independent_analytic_fixture(self):
        a=r.solve(self.branch,['0.02','0.7']);self.assertAlmostEqual(D(a['liquid_O2_fraction']),D(1)/9,places=25)
    def test_logit_roundtrip(self):
        with localcontext(b.context()):self.assertLess(abs(b.logistic(b.logit('.12'))-D('.12')),D('1e-80'))
    def test_invalid_logit_denied(self):
        with self.assertRaises(ValueError):b.logit('1')
    def test_distinct_phase_admission(self):
        with self.assertRaises(ValueError):b.solve(self.branch,['0.1','0.101'])
    def test_newton_budget_retained(self):
        with self.assertRaises(ArithmeticError):b.solve(self.branch,['0.04','0.6'],max_iterations=0)
    def test_fixed_point_budget_retained(self):
        with self.assertRaises(ArithmeticError):r.solve(self.branch,['0.02','0.7'],max_iterations=0)
    def test_parcel_exact(self):
        p=b.parcel('0.0123','0.63');L=list(map(F,p['liquid_amounts_exact']));V=list(map(F,p['vapor_amounts_exact']));z=list(map(F,p['bulk_amounts_exact']));self.assertEqual(sum(z),1);self.assertEqual([a+c for a,c in zip(L,V)],z)
    def test_hydrogen_absent(self):self.assertEqual(b.parcel('0.0123','0.63')['bulk_amounts_exact'][0],'0')
    def test_decomposition_analytic_closure(self):
        with localcontext(b.context()):
            # x*phiL=y*phiV;distinct authored fixture with exactly matched fugacity.
            out=b.decomposition('5000000','2000000','.01','.5',D(50).ln(),D(40).ln(),'0',D('1.03').ln())
            self.assertLess(abs(out['factorization_log_residual']),D('1e-80'));self.assertFalse(out['source_original_reduction_reproduced'])


if __name__=='__main__':unittest.main()
