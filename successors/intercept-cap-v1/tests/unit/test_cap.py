import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import model
import audit
import record
class Bounds(unittest.TestCase):
    def setUp(self): self.y=[Q(4),Q(3)]; self.r=[(Q(1),Q(1)),(Q(1,2),Q(1,2))]
    def test_one_mode_endpoint(self): self.assertEqual(model.outer(self.y,self.r,Q(0))[:2],(Q(2),Q(3)))
    def test_faster_positive_mode(self): self.assertTrue(model.outer(self.y,self.r,Q(0))[0]<=Q(8,3)<=model.outer(self.y,self.r,Q(0))[1])
    def test_endpoint_budget_amplification(self): self.assertEqual(model.outer(self.y,self.r,Q(1,10))[:2],(Q(17,10),Q(31,10)))
    def test_affine_voltage_shift(self): self.assertEqual(model.outer([v+7 for v in self.y],self.r,Q(0))[:2],(Q(9),Q(10)))
    def test_voltage_unit_scale(self): self.assertEqual(model.outer([1000*v for v in self.y],self.r,Q(0))[:2],(Q(2000),Q(3000)))
    def test_increasing_data_refusal(self): a,b,*_=model.outer([Q(3),Q(4)],self.r,Q(0)); self.assertGreater(a,b)
    def test_flat_exact_collapse(self): self.assertEqual(model.outer([Q(4),Q(4)],self.r,Q(0))[:2],(Q(4),Q(4)))
    def test_slow_cap_widens_lower(self): self.assertEqual(model.outer(self.y,[(Q(1),Q(1)),(Q(999,1000),Q(999,1000))],Q(0))[0],Q(-996))
    def test_all_points_active_constraint(self): self.assertEqual(model.outer(self.y+[Q(13,5)],self.r+[(Q(1,4),Q(1,4))],Q(0))[2],2)
    def test_box_endpoint_derivative_both_signs(self):
        boxes=[(Q(1),Q(1)),(Q(1,4),Q(1,2))]
        for y in [self.y,list(reversed(self.y))]: self.assertEqual(model.outer(y,boxes,Q(0)),audit.bound(y,boxes,Q(0)))
    def test_tied_active_first(self): self.assertEqual(model.outer([Q(4),Q(3),Q(3)],self.r+[self.r[1]],Q(0))[2:4],(1,1))
    def test_no_input_mutation(self): before=copy.deepcopy((self.y,self.r)); model.outer(self.y,self.r,Q(0)); self.assertEqual((self.y,self.r),before)
    def test_invalid_positive_time_domain(self):
        with self.assertRaises(ValueError): model.outer(self.y,[(Q(1),Q(1)),(Q(1),Q(1))],Q(0))
    def test_slow_family_budget(self):
        v=model.slow(Q(3),Q(1,10000),Q(1,1000),Q(24),Q(1)); self.assertLessEqual(v['new_uniform_error_upper_V'],Q(1,1000)); self.assertEqual(v['new_oriented_intercept_V'],Q(2))
    def test_zero_slack_refused(self):
        with self.assertRaises(ValueError): model.slow(Q(3),Q(1,1000),Q(1,1000),Q(24),Q(1))
    def test_family_voltage_scale(self):
        a=model.slow(Q(3),Q(0),Q(1,1000),Q(1),Q(1,100)); b=model.slow(Q(3000),Q(0),Q(1),Q(1),Q(10)); self.assertEqual(a['added_tau_h'],b['added_tau_h'])
    def test_family_arbitrary_amplitudes(self):
        for A in [Q(1,10**8),Q(1),Q(10**8)]:
            v=model.slow(Q(3),Q(0),Q(1,1000),Q(24),A); self.assertLessEqual(v['uniform_departure_upper_V'],Q(1,2000)); self.assertEqual(v['intercept_shift_oriented_V'],-A)
    def test_rational_exp_independent_bound(self):
        lo,hi=audit.exp_box(Q(1)); self.assertTrue(Q(367879,10**6)<lo<hi<Q(367880,10**6)); self.assertEqual(audit.exp_box(Q(0)),(Q(1),Q(1)))
    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError): record.decode(b'{"x":1,"x":2}')
    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError): record.decode(b'{"x":NaN}')
if __name__=='__main__': unittest.main()
