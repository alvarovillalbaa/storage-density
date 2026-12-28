"""T2 exact shape,hex and local-box controls;no measured cohort execution."""
from fractions import Fraction as Q
from math import lcm
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record

def fit(t,v):return kernel.fit(list(map(Q,t)),list(map(Q,v)))

class Controls(unittest.TestCase):
    def test_hex_binary64(self):self.assertEqual(audit.hex_rational((0.1).hex()),Q(0.1))
    def test_hex_negative_zero(self):self.assertEqual(audit.hex_rational('-0x0.0p+0'),0)
    def test_hex_subnormal(self):self.assertEqual(audit.hex_rational('0x0.0000000000001p-1022'),Q(1,2**1074))
    def test_nonfinite_refused(self):
        for s in ['inf','nan','0.1','0x1p+0']:
            with self.assertRaises(ValueError):audit.hex_rational(s)
    def test_line(self):self.assertEqual(fit([0,1,2],[1,2,3])['minimum_uniform_error_V'],'0')
    def test_concave_rise(self):self.assertEqual(fit([0,1,2,3],[0,2,3,3])['minimum_uniform_error_V'],'0')
    def test_decreasing_trace(self):self.assertEqual(fit([0,1,2],[3,2,1])['minimum_uniform_error_V'],'1')
    def test_convex_rise(self):self.assertEqual(fit([0,1,2],[0,1,4])['minimum_uniform_error_V'],'1/2')
    def test_irregular_clock(self):self.assertEqual(fit([0,1,3],[0,0,3])['minimum_uniform_error_V'],'1/2')
    def test_peak_tail(self):self.assertEqual(fit([0,1,2],[0,2,1])['minimum_uniform_error_V'],'1/2')
    def test_both_orientations(self):self.assertNotEqual(fit([0,1,2],[0,2,3])['minimum_uniform_error_V'],fit([0,1,2],[0,-2,-3])['minimum_uniform_error_V'])
    def test_duplicate_time(self):
        with self.assertRaises(ValueError):fit([0,0],[1,2])
    def test_source_length(self):
        with self.assertRaises(ValueError):fit([0,1],[1])
    def test_full_primal_dual(self):
        t=list(map(Q,[0,1,3,4]));v=list(map(Q,[0,0,3,2]));audit.verify_shape(t,v,kernel.fit(t,v))
    def test_false_primal_error(self):
        t=list(map(Q,[0,1,2]));v=list(map(Q,[0,1,4]));c=kernel.fit(t,v);c['minimum_uniform_error_V']='0'
        with self.assertRaises(ValueError):audit.verify_shape(t,v,c)
    def test_missing_hull_vertex(self):
        t=list(map(Q,[0,1,2]));v=list(map(Q,[0,2,3]));c=kernel.fit(t,v);c['majorant_source_knots']=[0,2]
        with self.assertRaises(ValueError):audit.verify_shape(t,v,c)
    def test_dual_weight_forgery(self):
        t=list(map(Q,[0,1,2]));v=list(map(Q,[0,1,4]));c=kernel.fit(t,v);c['critical_dual_witness']['left_weight']='0'
        with self.assertRaises(ValueError):audit.verify_shape(t,v,c)
    def test_translation(self):self.assertEqual(fit([0,1,2],[0,1,4])['minimum_uniform_error_V'],fit([0,1,2],[7,8,11])['minimum_uniform_error_V'])
    def test_positive_scaling(self):self.assertEqual(Q(fit([0,1,2],[0,3,12])['minimum_uniform_error_V']),3*Q(fit([0,1,2],[0,1,4])['minimum_uniform_error_V']))
    def engines(self):
        p=record.load(record.STAGE/'protocol.json');return record.engine(p),record.engine(p,True)
    def test_positive_geometric_spectrum(self):
        for f in self.engines():self.assertTrue(f((16,8,4,2),0))
    def test_concavity_insufficient_for_spectrum(self):
        self.assertEqual(fit([0,1,2,3],[0,2,3,3])['minimum_uniform_error_V'],'0')
        for f in self.engines():self.assertFalse(f((0,-2,-3,-3),0))
    def test_closed_box_boundary(self):
        for f in self.engines():self.assertFalse(f((0,2,0,2),0));self.assertTrue(f((0,2,0,2),1))
    def test_exact_normalization(self):
        v=Q(float.fromhex('0x1.0000000000001p+1'));scale=lcm(v.denominator,10000);self.assertEqual((v*scale).denominator,1);self.assertEqual((Q(1,10000)*scale).denominator,1);self.assertEqual(Q(int(v*scale),scale),v)
    def test_distinct_engines_small_boxes(self):
        a,b=self.engines()
        for y in [(0,-2,-3,-3),(8,4,2,1),(4,3,2,1),(0,1,-1,2),(8,8,8,8),(7,4,3,0)]:
            for e in [0,1,2]:self.assertEqual(a(y,e),b(y,e))

if __name__=='__main__':unittest.main()
