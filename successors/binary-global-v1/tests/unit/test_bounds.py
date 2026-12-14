"""T1 arithmetic and T2 analytic free-energy fixtures;no registered fluids."""
import unittest
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from interval import I,J,NEAR,entropy
import bounds as b
import reference as r


def contains(interval,value):return F(interval.lo)<=F(value)<=F(interval.hi)


class BoundTests(unittest.TestCase):
    def test_rational_operations(self):
        values=[F(-7,3),F(-1,7),F(2,9),F(13,5)]
        for x in values:
            for y in values:
                self.assertTrue(contains(I(x)+I(y),x+y));self.assertTrue(contains(I(x)*I(y),x*y));self.assertTrue(contains(I(x)/I(y),x/y))
    def test_interval_products_and_squares(self):
        a=I('-2','3');q=a.square();self.assertEqual(q.lo,0);self.assertEqual(q.hi,9)
        self.assertTrue(contains(a*I('-4','5'),-12));self.assertTrue(contains(a*I('-4','5'),15))
    def test_zero_division_refused(self):
        with self.assertRaises(ValueError):I('-1','1').reciprocal()
    def test_float_refused(self):
        with self.assertRaises(TypeError):I(.2)
    def test_transcendental_identity_enclosures(self):
        self.assertTrue(contains(I(2).ln().exp(),2));self.assertTrue(contains(I(2).sqrt().square(),2))
    def test_entropy_endpoints_and_midpoint(self):
        self.assertEqual(entropy(I(0)).lo,0);self.assertEqual(entropy(I(1)).hi,0)
        h=entropy(I(0,1));self.assertLessEqual(h.lo,NEAR.ln(D(2)).copy_negate());self.assertEqual(h.hi,0)
    def test_jet_exact_polynomial(self):
        x,w=J.variable(I(F(1,3)),0),J.variable(I(F(2,5)),1);q=x**2+3*x*w+2*w**2
        self.assertTrue(contains(q.g[0],F(2,3)+F(6,5)));self.assertTrue(contains(q.g[1],1+F(8,5)))
        for row,values in zip(q.h,[[2,3],[3,4]]):
            for a,v in zip(row,values):self.assertTrue(contains(a,v))
    def test_partition_complete(self):self.assertEqual(r.partition(['a','bc','bd']),3)
    def test_partition_hole_denied(self):
        with self.assertRaises(ValueError):r.partition(['a','bc'])
    def test_partition_overlap_denied(self):
        with self.assertRaises(ValueError):r.partition(['a','ab','b'])
    def ideal(self):
        p=dict(P=I(1),R=I(1),T=I(1),ao=I(0),aw=I(0),across=I(0),bo=I(1),bw=I(1),sqrt2=I(2).sqrt())
        with localcontext(NEAR):mu=str((1-D(2).ln()).quantize(D('1e-40')))
        return p,[mu,mu]
    def test_two_free_energy_expressions(self):
        p,mu=self.ideal();a=b.functional(I('.3'),I('-.2'),p,mu,False);c=b.functional(I('.3'),I('-.2'),p,mu,True)
        self.assertLessEqual(max(a.v.lo,c.v.lo),min(a.v.hi,c.v.hi))
        for i in range(2):self.assertLessEqual(max(a.g[i].lo,c.g[i].lo),min(a.g[i].hi,c.g[i].hi))
        for i in range(2):
            for j in range(2):self.assertLessEqual(max(a.h[i][j].lo,c.h[i][j].lo),min(a.h[i][j].hi,c.h[i][j].hi))
    def test_analytic_global_fixture(self):
        p,mu=self.ideal();protocol=dict(domain=['0','1','-8','8'],epsilon_G_over_RT='0.0001',maximum_boxes=2047,maximum_depth=40)
        out=b.certificate(p,mu,[['0.5','0']],protocol);self.assertEqual(out['status'],'CERTIFIED_EPSILON_PLANE');self.assertEqual(r.partition([v['path'] for v in out['leaves']]),len(out['leaves']))
    def test_budget_remains_indeterminate(self):
        p,mu=self.ideal();out=b.certificate(p,mu,[['0.5','0']],dict(domain=['0','1','-8','8'],epsilon_G_over_RT='0.0001',maximum_boxes=0,maximum_depth=40));self.assertEqual(out['status'],'INDETERMINATE_BUDGET');self.assertEqual(out['unresolved'],[''])


if __name__=='__main__':unittest.main()
