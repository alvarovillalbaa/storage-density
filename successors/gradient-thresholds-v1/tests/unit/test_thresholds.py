"""Analytic quadratic duals,strict interval endpoints and scalar boundary controls."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import threshold_math as m
import threshold_audit as a

class Controls(unittest.TestCase):
    def test_interior_exact_threshold_enclosed(self):
        r=m.threshold((Q(-1),)*2,(Q(1),)*2,(Q(1),)*2,Q(1));lo,hi=map(Q,r['critical_b_interval'])
        self.assertLessEqual(lo,Q(1,4));self.assertGreaterEqual(hi,Q(1,4));self.assertEqual(r['witness_width'],'1/2')

    def test_convex_quadratic_max_at_cap(self):
        r=m.threshold((Q(1),)*2,(Q(-3),)*2,(Q(1),)*2,Q(1));self.assertEqual(r['witness_method'],'AT_CAP');lo,hi=map(Q,r['critical_b_interval']);self.assertLessEqual(lo,2);self.assertGreaterEqual(hi,2)

    def test_no_positive_threshold(self):self.assertEqual(m.threshold((Q(1),)*2,(Q(1),)*2,(Q(1),)*2,Q(1))['critical_b_interval'],['0','0'])

    def test_flat_zero_threshold(self):self.assertEqual(m.threshold((Q(0),)*2,(Q(0),)*2,(Q(1),)*2,Q(1))['witness_width'],None)

    def test_false_upper_dual_refused(self):
        with self.assertRaises(AssertionError):a.quadratic_dual(Q(-1),Q(1),Q(1),Q(1,5),Q(1),Counter())

    def test_strict_band_endpoint(self):
        t=Q(1,2);self.assertEqual(-1+t+Q(1,4)/t,0);self.assertLess(-1+t+Q(249,1000)/t,0)

    def test_kappa_exact_center(self):self.assertEqual(m.kappa(Q(1,2)),(Q(4),Q(4)))

    def test_kappa_reflection_overlap(self):
        lo,hi=m.kappa(Q(3,20));u,v=m.kappa(Q(17,20));self.assertLessEqual(max(lo,u),min(hi,v));a.old.enclosed(list(map(str,(lo,hi))),a.kappa(Q(3,20)))

    def test_center_all_field_threshold_exact(self):
        view={'view_id':'control','w':'3','mean':'1/2'};selected=[{'pair_index':0,'status':'ELIGIBLE','critical_b_interval':['1','3/2'],'witness_width':'1/2'}]
        r=m.summarize(view,selected,[{}]);self.assertEqual(r['all_field_critical_b_interval'],['2','2']);self.assertEqual(r['all_field_critical_status'],'EXACT_POSITIVE')

    def test_inherited_asymmetric_metastable_case(self):
        r=m.profile(0,0,Q(4),Q(3,20),{'l':'1/20','h':'11/20'},Q(1,10**16));self.assertGreater(Q(r['critical_b_interval'][0]),Q(2,5))
        self.assertGreater(Q(r['critical_b_interval'][0]),Q(8,51))

def case(C,A,g,cap):
    C,A,g,cap=map(Q,(C,A,g,cap))
    def test(self):
        r=m.threshold((C,C),(A,A),(g,g),cap);a.verify_card(r,(C,C),(A,A),(g,g),cap,Counter())
        lo,hi=map(Q,r['critical_b_interval']);self.assertLess(hi-lo,Q(1,10**16))
    return test

cases=[('-1','1','1'),('-2','1','2'),('1','-3','1'),('1','1','1'),('-1','0','2')]
for i,(C,A,g) in enumerate(cases):
    for j,cap in enumerate(['1/4','1/2','3/4','1']):setattr(Controls,'test_quadratic_'+str(i)+'_'+str(j),case(C,A,g,cap))

if __name__=='__main__':unittest.main()
