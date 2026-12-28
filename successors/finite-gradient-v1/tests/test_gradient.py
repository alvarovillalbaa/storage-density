"""Authored analytic controls,not physical observations or calibration."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import model


class GradientControls(unittest.TestCase):
    def test_01_convex_bulk_decays(self):self.assertEqual(model.state(1,Q(1,2),1)['linear_status'],'DECAYING')
    def test_02_exact_first_neutral(self):self.assertEqual(model.state(3,Q(1,2),2)['neutral_modes'],[1])
    def test_03_negative_bulk_can_decay(self):
        r=model.state(3,Q(1,2),4);self.assertLess(r['bulk_curvature'],0);self.assertEqual(r['linear_status'],'DECAYING')
    def test_04_exact_higher_neutral(self):
        r=model.state(4,Q(1,2),1);self.assertEqual(r['growing_modes'],[1]);self.assertEqual(r['neutral_modes'],[2])
    def test_05_fastest_tie(self):self.assertEqual(model.state(3,Q(1,2),Q(2,5))['largest_growth_modes'],[1,2])
    def test_06_infinite_tail_monotone(self):
        r=model.state(6,Q(1,2),Q(1,100));self.assertEqual(r['growing_modes'][-1],28);self.assertLess(r['tail']['next_minus_last_sigma'],0)
    def test_07_fixed_inventory_excludes_zero(self):
        r=model.state(3,Q(1,2),1);self.assertTrue(r['constant_mode_excluded_by_fixed_mean']);self.assertNotIn(0,[m['n'] for m in r['modes']])
    def test_08_invalid_composition(self):
        for x in [0,1,-1,2]:
            with self.assertRaises(ValueError):model.state(3,x,1)
    def test_09_invalid_gradient(self):
        for b in [0,-1]:
            with self.assertRaises(ValueError):model.state(3,Q(1,2),b)
    def test_10_mode_budget_refuses(self):
        with self.assertRaises(ValueError):model.state(6,Q(1,2),Q(1,100),cap=2)
    def test_11_composition_symmetry(self):self.assertEqual(model.state(6,Q(1,4),1)['modes'],model.state(6,Q(3,4),1)['modes'])
    def test_12_global_bound_at_equality(self):self.assertTrue(model.profile(3,2)['uniform_unique_global_minimum_certified'])
    def test_13_local_decay_is_not_global_certificate(self):
        r=model.state(3,Q(1,100),Q(1,100));self.assertEqual(r['linear_status'],'DECAYING');self.assertEqual(r['global_status'],'NOT_DETERMINED')
    def test_14_continuous_spinodal(self):
        r=model.profile(3,1)['finite_spinodal'];lo,hi=r['width'];self.assertLessEqual(lo*lo,Q(1,5));self.assertGreaterEqual(hi*hi,Q(1,5))
    def test_15_critical_center_profile(self):self.assertEqual(model.profile(4,4)['finite_spinodal']['status'],'CENTER_MARGINAL_ONLY')
    def test_16_energy_raised_at_neutral(self):self.assertEqual(model.trial(3,2,Q(1,4))['status'],'RAISED_ENERGY_TRIAL')
    def test_17_small_trial_lowers_energy(self):self.assertEqual(model.trial(Q(201,100),Q(1,100),Q(1,256))['status'],'LOWER_ENERGY_TRIAL')
    def test_18_larger_trial_can_raise_energy(self):self.assertEqual(model.trial(Q(201,100),Q(1,100),Q(1,4))['status'],'RAISED_ENERGY_TRIAL')
    def test_19_trial_mass_boundaries_tail(self):
        r=model.trial(4,1,Q(1,4));self.assertEqual(r['mean_residual'],0);self.assertTrue(r['natural_and_no_flux_boundaries_exact']);self.assertLess(r['tail_upper'],Q(1,10**12))
    def test_20_invalid_amplitude(self):
        for a in [0,-1,Q(1,3)]:
            with self.assertRaises(ValueError):model.trial(3,1,a)


if __name__=='__main__':unittest.main()
