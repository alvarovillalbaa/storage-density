"""Authored optimality, orientation, clock and slow-mode controls before source fits."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import record;import model;import audit


class Passive(unittest.TestCase):
    def example(self,values,times=None):
        y=list(map(Q,values));t=list(map(Q,times)) if times is not None else list(map(Q,range(len(y))));r=model.fit(t,y)
        r.update(fit_id='authored',trace_id='authored',window_id='authored',first_source_index=0,last_source_index=len(y)-1,orientation=1)
        audit.primal_dual(record.pack(r),t,y);return r,t,y

    def test_01_constant(self):
        r,_,_=self.example(['3','3','3']);self.assertEqual(r['minimum_uniform_error_V'],0)

    def test_02_linear_decay(self):
        r,_,_=self.example(['3','2','1']);self.assertEqual(r['minimum_uniform_error_V'],0)

    def test_03_convex_decay(self):
        r,_,_=self.example(['4','2','1','1/2']);self.assertEqual(r['minimum_uniform_error_V'],0)

    def test_04_increasing_record(self):
        r,_,_=self.example(['0','1','2']);self.assertEqual(r['minimum_uniform_error_V'],1);self.assertEqual(r['critical_dual_witness']['kind'],'MONOTONE')

    def test_05_concave_decrease(self):
        r,_,_=self.example(['3','2','0']);self.assertEqual(r['minimum_uniform_error_V'],Q(1,4))

    def test_06_nonlocal_chord(self):
        r,_,_=self.example(['5','4','4','4','1']);self.assertEqual(r['minimum_uniform_error_V'],1)

    def test_07_flat_tail(self):
        r,_,_=self.example(['3','1','2','2']);self.assertEqual(r['minorant_source_knots'],[0,1]);self.assertEqual(r['minimum_uniform_error_V'],Q(1,2))

    def test_08_nonuniform_clock(self):
        r,_,_=self.example(['3','5/2','0'],['0','1','3']);self.assertEqual(r['minimum_uniform_error_V'],Q(1,4))

    def test_09_printed_clock_not_nominalized(self):
        a,_,_=self.example(['3','2','1'],['0','1','2']);b,_,_=self.example(['3','2','1'],['0','1','20000000000000001/10000000000000000'])
        self.assertNotEqual(a['fitted_oriented_curve_sha256'],b['fitted_oriented_curve_sha256'])

    def test_10_translation_equivariance(self):
        r,t,y=self.example(['3','2','0']);s=model.fit(t,[v+Q(1000,7) for v in y]);self.assertEqual(s['minimum_uniform_error_V'],r['minimum_uniform_error_V']);self.assertEqual(s['minorant_source_knots'],r['minorant_source_knots'])

    def test_11_positive_scaling(self):
        r,t,y=self.example(['3','2','0']);self.assertEqual(model.fit(t,[7*v for v in y])['minimum_uniform_error_V'],7*r['minimum_uniform_error_V'])

    def test_12_negative_oriented_discharge(self):
        r,_,_=self.example(['-3','-4','-9/2']);self.assertEqual(r['minimum_uniform_error_V'],0)

    def test_13_two_points(self):
        r,_,_=self.example(['1','3']);self.assertEqual(r['minimum_uniform_error_V'],1)

    def test_14_tiny_nonzero_defect(self):
        eps=Q(1,10**50);r,_,_=self.example([3,2+eps,1]);self.assertEqual(r['minimum_uniform_error_V'],eps/2)

    def test_15_invalid_clock(self):
        for t in [[Q(0),Q(0)],[Q(1),Q(0)]]:
            with self.assertRaises(ValueError):model.fit(t,[Q(1),Q(0)])

    def test_16_invalid_shape(self):
        with self.assertRaises(ValueError):model.fit([Q(0)],[Q(1)])
        with self.assertRaises(ValueError):model.fit([Q(0),Q(1)],[Q(1)])

    def test_17_dual_coefficient_forgery(self):
        r,t,y=self.example(['3','2','0']);fake=record.pack(r);fake['critical_dual_witness']['left_weight']='0'
        with self.assertRaises(AssertionError):audit.primal_dual(fake,t,y)

    def test_18_primal_hull_forgery(self):
        r,t,y=self.example(['3','2','0']);fake=record.pack(r);fake['minorant_source_knots']=[0]
        with self.assertRaises(AssertionError):audit.primal_dual(fake,t,y)

    def test_19_optimal_error_forgery(self):
        r,t,y=self.example(['3','2','0']);fake=record.pack(r);fake['minimum_uniform_error_V']='0'
        with self.assertRaises(AssertionError):audit.primal_dual(fake,t,y)

    def test_20_slow_mode_small_allowance(self):
        r=model.slow_mode('1/100','1/100000','24');audit.slow_control(record.pack(r),'1/100','1/100000','24');self.assertEqual(r['tau_h'],24000);self.assertEqual(r['asymptote_shift_oriented_V'],Q(-1,100))

    def test_21_slow_mode_large_argument(self):
        r=model.slow_mode('1/1000','1/1000','1');audit.slow_control(record.pack(r),'1/1000','1/1000','1');self.assertLess(r['supremum_curve_difference_V'][1],Q(1,1000))

    def test_22_slow_mode_forgery(self):
        r=record.pack(model.slow_mode('1/200','1/10000','12'));r['supremum_curve_difference_V']=['0','0']
        with self.assertRaises(AssertionError):audit.slow_control(r,'1/200','1/10000','12')

    def test_23_source_parsers_and_pins(self):
        a,b=record.source(),audit.source();self.assertEqual(a,b);self.assertEqual(len(a),18);self.assertEqual(sum(len(t['times']) for t in a),25938)

    def test_24_invalid_slow_mode(self):
        for args in [('0','1','1'),('1','0','1'),('1','1','0'),('1','2','1')]:
            with self.assertRaises(ValueError):model.slow_mode(*args)


if __name__=='__main__':unittest.main()
