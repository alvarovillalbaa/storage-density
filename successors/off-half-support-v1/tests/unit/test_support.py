"""Analytic and cross-arithmetic controls before full source-matrix capture."""
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(HERE))
import support_math as primary
import support_audit as audit
import support_records as record

def old(w,m,b):
    w,m,b=map(Q,[w,m,b]);h=1/(m*(1-m))-2*w+b
    return {'case_id':'authored','profile_id':'toy','x':str(m),'w':str(w),'b':str(b),
        'global_status':'UNIFORM_UNIQUE_GLOBAL_MINIMUM' if b+4-2*w>=0 else 'NOT_DETERMINED',
        'linear_status':'GROWING' if h<0 else 'MARGINAL' if h==0 else 'DECAYING','first_hessian':str(h)}

class SupportTests(unittest.TestCase):
    def test_01_log_one(self):self.assertEqual(primary.logarithm(Q(1)),(Q(0),Q(0)))
    def test_02_log_nesting(self):
        for x in map(Q,['1/99','1/4','2/3','1','2','4','99']):
            lo,hi=primary.logarithm(x);a,b=audit.log_interval(x);self.assertLessEqual(lo,a);self.assertLessEqual(b,hi)
    def test_03_decimal_log_control(self):
        with localcontext() as ctx:
            ctx.prec=100
            for x in [Q(1,99),Q(2),Q(99)]:
                lo,hi=primary.logarithm(x);value=(Decimal(x.numerator)/Decimal(x.denominator)).ln()
                self.assertLessEqual(Decimal(lo.numerator)/Decimal(lo.denominator),value)
                self.assertGreaterEqual(Decimal(hi.numerator)/Decimal(hi.denominator),value)
    def test_04_log_reciprocal(self):
        for x in [Q(7,3),Q(100)]:
            a,b=primary.logarithm(x);c,d=primary.logarithm(1/x);self.assertLessEqual(a+c,0);self.assertGreaterEqual(b+d,0)
    def test_05_center(self):self.assertEqual(primary.curvature(Q(1,2)),(Q(4),Q(4)))
    def test_06_reflection(self):self.assertEqual(primary.curvature(Q(1,100)),primary.curvature(Q(99,100)))
    def test_07_stronger_than_four(self):self.assertGreater(primary.curvature(Q(1,4))[0],4)
    def test_08_below_local_curvature(self):self.assertLess(primary.curvature(Q(1,10))[1],Q(100,9))
    def test_09_independent_curvature(self):
        for x in [Q(1,100),Q(1,4),Q(1,2),Q(3,4),Q(99,100)]:
            lo,hi=primary.curvature(x);a,b=audit.curvature(x);self.assertLessEqual(lo,a);self.assertLessEqual(b,hi)
    def test_10_sharp_reflection(self):self.assertEqual(primary.support_probe(Q(9,10),Q(1,10))['status'],'EQUALITY_BY_IDENTITY')
    def test_11_tangent_equality(self):self.assertEqual(primary.support_probe(Q(1,10),Q(1,10))['gap_interval'],['0','0'])
    def test_12_strict_probe(self):self.assertEqual(primary.support_probe(Q(1,2),Q(1,10))['status'],'STRICT_POSITIVE_PROBE')
    def test_13_endpoint_probe(self):
        for c in [Q(0),Q(1)]:self.assertEqual(primary.support_probe(c,Q(1,10))['status'],'STRICT_POSITIVE_PROBE')
    def test_14_old_global_retained(self):self.assertEqual(primary.state(old(3,Q(1,10),2))['global_status'],'UNIFORM_UNIQUE_GLOBAL_MINIMUM')
    def test_15_new_global(self):self.assertTrue(primary.state(old(3,Q(1,10),1))['new_uniform_minimum_certificate'])
    def test_16_locally_stable_unknown(self):
        row=primary.state(old(6,Q(1,20),Q(1,100)));self.assertEqual(row['parent_linear_status'],'DECAYING');self.assertEqual(row['global_status'],'NOT_DETERMINED')
    def test_17_unstable_unknown(self):
        row=primary.state(old(3,Q(1,2),Q(1,100)));self.assertEqual(row['parent_linear_status'],'GROWING');self.assertEqual(row['global_status'],'NOT_DETERMINED')
    def test_18_center_equality(self):
        row=primary.state(old(3,Q(1,2),2));self.assertEqual(row['support_margin_interval'],['0','0']);self.assertEqual(row['global_status'],'UNIFORM_UNIQUE_GLOBAL_MINIMUM')
    def test_19_boundary_all(self):self.assertEqual(primary.boundary(Q(4))['status'],'ALL_MEANS_CERTIFIED')
    def test_20_boundary_endpoints(self):
        v=Q(6);r=primary.boundary(v,24);lo,hi=map(Q,r['lower_boundary_interval'])
        self.assertEqual(hi-lo,Q(1,2**25));self.assertGreaterEqual(audit.curvature(lo)[0],v);self.assertLessEqual(audit.curvature(hi)[1],v)
        self.assertEqual(list(map(Q,r['upper_boundary_interval'])),[1-hi,1-lo])
    def test_21_boundary_monotone(self):
        a=primary.boundary(Q(5),24);b=primary.boundary(Q(6),24)
        self.assertLess(Q(b['lower_boundary_interval'][1]),Q(a['lower_boundary_interval'][0]))
    def test_22_domain_refusals(self):
        for x in [Q(-1),Q(0),Q(1),Q(2)]:
            with self.assertRaises(ValueError):primary.curvature(x)
        with self.assertRaises(ValueError):primary.logarithm(Q(0))
        with self.assertRaises(ValueError):primary.boundary(Q(33))
    def test_23_source_independence_guard(self):
        with self.assertRaisesRegex(AssertionError,'imported primary'):audit.independent_process()
    def test_24_exclusive_and_strict_records(self):
        with tempfile.TemporaryDirectory(prefix='off-half-unit-') as d:
            p=Path(d)/'r.json';record.write(p,{'test':1});self.assertEqual(record.load(p),{'test':1})
            with self.assertRaises(FileExistsError):record.write(p,{'test':2})
            p.write_text('{"x":1,"x":2}')
            with self.assertRaises(ValueError):record.load(p)

if __name__=='__main__':unittest.main()
