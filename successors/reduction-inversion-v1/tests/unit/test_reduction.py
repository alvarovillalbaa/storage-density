"""Distinct analytic fixtures for exact conditional inverse processing."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from intervals import B,scalar,water_status
from reduction import invert

class TestReduction(unittest.TestCase):
    def example(self,K='100',x=('1/50','1/25')):return invert('10',K,x,'2','1/2',['1/2','1','2','3'])
    def test_01_exact_add(self):self.assertEqual((B('1/7')+B('2/7')).dump(),['3/7','3/7'])
    def test_02_signed_product(self):self.assertEqual((B(-2,3)*B(-4,5)).dump(),['-12','15'])
    def test_03_subtraction(self):self.assertEqual((B(1,3)-B(-2,5)).dump(),['-4','5'])
    def test_04_positive_reciprocal(self):self.assertEqual((1/B(2,4)).dump(),['1/4','1/2'])
    def test_05_negative_reciprocal(self):self.assertEqual((1/B(-4,-2)).dump(),['-1/2','-1/4'])
    def test_06_zero_divisor(self):
        with self.assertRaises(ValueError):1/B(-1,1)
    def test_07_float_refused(self):
        with self.assertRaises(TypeError):scalar(.1)
    def test_08_bool_refused(self):
        with self.assertRaises(TypeError):scalar(True)
    def test_09_order_refused(self):
        with self.assertRaises(ValueError):B(2,1)
    def test_10_nominal_scalar(self):
        a=self.example();self.assertEqual(a['frozen_pure_O2_fugacity_scalar_exact'],'2/5');self.assertEqual(a['frozen_water_pressure_Pa_exact'],'5')
    def test_11_proxy_decreasing_with_x(self):self.assertEqual(self.example()['frozen_processing_proxy_Pa_exact'],['50','100'])
    def test_12_fugacity_multiplier(self):self.assertEqual(self.example()['required_fugacity_multiplier_at_frozen_water_exact'],['1','2'])
    def test_13_inverse_pressure_affine(self):self.assertEqual(self.example()['required_water_pressure_at_frozen_fugacity_Pa_exact'],['0','5'])
    def test_14_all_pressure_admissible(self):self.assertEqual(self.example()['water_only_status'],'ADMISSIBLE_FOR_ALL_ENCLOSED_COMPOSITIONS')
    def test_15_no_pressure_admissible(self):self.assertEqual(self.example('300')['water_only_status'],'NO_ADMISSIBLE_WATER_PRESSURE')
    def test_16_zero_straddling_retained(self):self.assertEqual(self.example('200')['water_only_status'],'COMPOSITION_BOX_STRADDLES_ZERO_WATER_PRESSURE')
    def test_17_zero_boundary_is_allowed(self):self.assertEqual(water_status(B(0)),'ADMISSIBLE_FOR_ALL_ENCLOSED_COMPOSITIONS')
    def test_18_pure_fugacity_minimum(self):self.assertEqual(self.example()['minimum_fugacity_over_nonnegative_water_exact'],['1/5','2/5'])
    def test_19_curve_order(self):
        c=self.example()['joint_tradeoff'];self.assertLess(F(c[0]['required_water_pressure_Pa_exact'][0]),F(c[-1]['required_water_pressure_Pa_exact'][0]))
    def test_20_degenerate_identity(self):
        a=self.example(x=('3/100','3/100'));phi=F(a['frozen_pure_O2_fugacity_scalar_exact']);water=F(a['required_water_pressure_at_frozen_fugacity_Pa_exact'][0]);self.assertEqual(phi*(10-water)/F('3/100'),100)
    def test_21_long_exact_fraction(self):
        n=F(10**90+3,10**92+7);self.assertEqual((B(n)/B(n)).dump(),['1','1'])
    def test_22_invalid_fraction_domain(self):
        with self.assertRaises(ValueError):self.example(x=('0','1/10'))
    def test_23_nonpositive_scalar(self):
        with self.assertRaises(ValueError):self.example('0')
    def test_24_duplicate_curve_input(self):
        with self.assertRaises(ValueError):invert(10,100,['1/50','1/25'],2,'1/2',['1','1'])

if __name__=='__main__':unittest.main()
