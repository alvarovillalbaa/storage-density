"""Authored exact calculus/mode/scalar controls,not empirical phase tests."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kernel
import audit
import record


class CouplingTests(unittest.TestCase):
    def test_root_exact(self):self.assertEqual(kernel.root(F(4)),(2,2))
    def test_root_non_square(self):
        lo,hi=kernel.root(F(2));self.assertTrue(lo*lo<=2<=hi*hi)
    def test_root_refusal(self):
        with self.assertRaises(ValueError):kernel.root(F(-1))
    def test_separate_root(self):
        a,b=kernel.root(F(3,2));c,d=audit.root(F(3,2));self.assertTrue(a<=c<=d<=b)
    def test_composition_reflection(self):
        a=kernel.composition(F(1,4));b=kernel.composition(F(3,4))
        self.assertEqual(a['C_bounds'],b['C_bounds']);self.assertEqual(a['mean_offset_abs'],b['mean_offset_abs'])
    def test_composition_domain(self):
        for m in [0,1]:
            with self.assertRaises(ValueError):kernel.composition(m)
    def test_constant_audit(self):audit.composition(record.pack(kernel.composition(F(1,4))))
    def test_variance_cap(self):self.assertEqual(kernel.composition(F(1,4))['variance_cap'],F(3,16))
    def test_log_one(self):self.assertEqual(audit.logarithm(F(1)),(0,0))
    def test_log_reciprocal(self):
        a,b=audit.logarithm(F(3));c,d=audit.logarithm(F(1,3));self.assertEqual((c,d),(-b,-a))
    def test_center_kappa(self):self.assertEqual(audit.kappa(F(1,2)),(4,4))
    def test_kappa_reflection(self):self.assertEqual(audit.kappa(F(1,4)),audit.kappa(F(3,4)))
    def test_quartic_derivative_identity(self):
        for c in [F(1,10),F(1,4),F(1,2),F(3,4),F(9,10)]:
            s=c*(1-c);actual=2/c**3+2/(1-c)**3-32
            self.assertEqual(actual,(F(1,4)-s)*(32*s*s+8*s+8)/s**3);self.assertGreaterEqual(actual,0)
    def test_global_remainder_outside_nodes(self):
        def entropy(c):
            a,b=audit.logarithm(c);d,e=audit.logarithm(1-c);return c*a+(1-c)*d,c*b+(1-c)*e
        m=F(1,4);h=entropy(m);lp=audit.logarithm(m/(1-m));k=audit.kappa(m)
        for c in [F(1,8),F(1,2),F(7,8)]:
            value=entropy(c);u=c-m
            tangent=max(lp[0]*u,lp[1]*u)
            lower=value[0]-h[1]-tangent-k[1]*u*u/2
            self.assertGreater(lower,F(4,3)*u*u*(u-(1-2*m))**2)
    def test_spectral_gap_two_modes(self):
        p,q=F(1,10),F(1,20);A=(p*p+q*q)/2;B=(p*p+4*q*q)/2;t2=q*q/(p*p+q*q)
        self.assertEqual(B,A*(1+3*t2))
    def test_cubic_complement_control(self):
        m,p,q=F(1,4),F(1,10),F(1,20);A=(p*p+q*q)/2;t=kernel.root(q*q/(p*p+q*q))[1]
        cubic=3*p*p*q/4;C=kernel.composition(m)['C_bounds'][1]
        self.assertLess(cubic,A*C*t)
    def test_endpoint_scalar_dual(self):
        c=kernel.scalar(F(1,10),F(1,2),F(2));self.assertEqual(c['method'],'AT_SPLIT')
        audit.scalar(record.pack(c),F(1,2),F(1,10),F(2),'1e-20')
    def test_interior_scalar_dual(self):
        c=kernel.scalar(F(100),F(1,2),F(2));self.assertEqual(c['method'],'INTERIOR_QUADRATIC')
        audit.scalar(record.pack(c),F(1,2),F(100),F(2),'1e-20')
    def test_strict_scalar_gain(self):
        for D in [F(1,10),F(1),F(100)]:self.assertLess(kernel.scalar(D,F(1,2),F(2))['auxiliary_supremum_bounds'][1],D)
    def test_scalar_domain(self):
        for args in [(0,F(1,2),2),(1,0,2),(1,F(1,2),0),(1,1,F(1,10))]:
            with self.assertRaises(ValueError):kernel.scalar(*args)
    def test_witness_not_field(self):self.assertIs(kernel.scalar(F(1),F(1,2),F(2))['composition_field_witness'],False)
    def test_dual_corruption(self):
        c=record.pack(kernel.scalar(F(1),F(1,2),F(2)));c['dual_quadratic_coefficients'][0]='-1'
        with self.assertRaises(ValueError):audit.scalar(c,F(1,2),F(1),F(2),'1e-20')
    def test_inward_upper_corruption(self):
        c=record.pack(kernel.scalar(F(1),F(1,2),F(2)));c['auxiliary_supremum_bounds'][1]='0'
        with self.assertRaises(ValueError):audit.scalar(c,F(1,2),F(1),F(2),'1e-20')
    def test_parent_identified_reuse(self):
        old={'view_id':'x','w':'0','mean':'1/4','all_field_critical_status':'EXACT_ZERO','all_field_critical_b_interval':['0','0'],
             'uniform_global_sufficient_boundary_interval':['-1','-1']}
        self.assertEqual(kernel.view(old,kernel.composition(F(1,4)),'1e-20')['action'],'REUSED_IDENTIFIED_PARENT')


if __name__=='__main__':unittest.main()
