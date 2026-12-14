"""Small analytic all-rate/endpoint/counterexample controls before full study."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import kernel as k
import audit as a
ALPHA=[F(i,4) for i in range(5)]
Q=[[1,F(-1,20)],[2,F(11,40)],[3,F(-9,20)],[4,F(9,40)]]


class ContinuumControls(unittest.TestCase):
    def test_exp_zero(self):self.assertEqual(k.expminus(0),(1,1))
    def test_exp_unit(self):
        for fn in [k.expminus,a.negative_exp]:
            lo,hi=fn(1);self.assertTrue(F(1,3)<lo<=hi<F(1,2))
    def test_exp_refinement(self):
        for x in [F(1,4096),F(1,8),1,8,63,64,79,80,10000]:
            lo,hi=k.expminus(x);al,ah=a.negative_exp(x);self.assertTrue(lo<=al<=ah<=hi)
    def test_negative_exp_domain(self):
        with self.assertRaises(ValueError):k.expminus(-1)
    def test_ratio_zero_time(self):self.assertEqual(k.ratio(0,F(2)),(1,1))
    def test_ratio_final_time(self):self.assertEqual(k.ratio(1,F(2)),(0,0))
    def test_ratio_zero_rate(self):self.assertEqual(k.ratio(F(1,4),0),(F(3,4),F(3,4)))
    def test_ratio_infinite_rate(self):self.assertEqual(k.ratio(F(1,4),None),(0,0))
    def test_ratio_infinite_initial(self):self.assertEqual(k.ratio(0,None),(1,1))
    def test_ratio_refinement(self):
        for x in [0,F(1,4096),1,16,128,None]:
            lo,hi=k.ratio(F(1,3),x);al,ah=a.basis(F(1,3),x);self.assertTrue(lo<=al<=ah<=hi)
    def test_ratio_monotonic(self):
        self.assertGreater(k.ratio(F(1,3),1)[0],k.ratio(F(1,3),2)[1])
    def test_ratio_domain(self):
        with self.assertRaises(ValueError):k.ratio(2,1)
    def test_dual_sum(self):self.assertEqual(sum(v for i,v in Q),0)
    def test_dual_norm(self):self.assertEqual(sum(abs(v) for i,v in Q),1)
    def test_finite_grid_counterexample(self):
        def poly(z):return sum(q*z**i for i,q in Q)
        self.assertLess(poly(F(1,4)),0);self.assertLess(poly(F(3,4)),0);self.assertGreater(poly(F(1,2)),0)
    def test_counterexample_rate(self):self.assertGreater(k.point(Q,ALPHA,F(3))[0],0)
    def test_monotone_dual_ratio(self):self.assertEqual(k.point([[0,F(-1,2)],[4,F(1,2)]],ALPHA,F(2)),(F(-1,2),F(-1,2)))
    def test_infinite_cell(self):self.assertGreaterEqual(k.cell_upper(Q,ALPHA,F(16),None),a.point(Q,ALPHA,F(32))[1])
    def test_finite_cell(self):self.assertGreaterEqual(k.cell_upper(Q,ALPHA,F(1),F(4)),a.point(Q,ALPHA,F(3))[1])
    def test_repair_sum(self):self.assertEqual(sum(v for i,v in k.repair(Q,F(1,10),5)),0)
    def test_repair_norm(self):self.assertLessEqual(sum(abs(v) for i,v in k.repair(Q,F(1,10),5)),1)
    def test_empty_dual(self):
        self.assertEqual(k.cover([],ALPHA,{'cover':{}})['B_upper'],0);self.assertEqual(k.repair([],F(0),5),[])
    def test_small_adaptive_cover(self):
        p={'cover':{'octave_first':-2,'octave_last_exclusive':3,'subdivisions_per_octave':2,'maximum_leaves_per_nonempty_seed':32,'nonnegative_B_gap_target':'1/1000'}}
        c=k.cover(Q,ALPHA,p);self.assertGreater(c['B_upper'],0);self.assertLessEqual(c['leaves'],32)
        for x,y in zip(c['breakpoints_x'],c['breakpoints_x'][1:]):self.assertLessEqual(a.upper(Q,ALPHA,x,y),c['B_upper'])
        repaired=k.repair(Q,c['B_upper'],5)
        for x in [F(1,16),1,3,16,10000]:self.assertLess(a.point(repaired,ALPHA,x)[1],0)
    def test_origin_cell(self):self.assertGreaterEqual(k.cell_upper(Q,ALPHA,F(0),F(1)),a.point(Q,ALPHA,F(1,2))[1])


if __name__=='__main__':unittest.main()
