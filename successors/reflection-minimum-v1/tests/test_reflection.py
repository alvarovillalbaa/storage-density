import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from math import comb
import unittest
import kernel as k
import audit as a
import record

class ReflectionTests(unittest.TestCase):
    def setUp(self):self.p=record.load(record.HERE/'protocol.json')
    def test_gate_normalization(self):self.assertEqual((Q(3)-2)/2,(2*Q(3)-4)/4)
    def test_global_branch_gate(self):self.assertEqual(k.classify_branch(Q(3),[Q(3,4),Q(4,5)]),'GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION')
    def test_equality_gate_certified(self):self.assertEqual(k.classify_branch(Q(3),[Q(1,2),Q(3,4)]),'GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION')
    def test_below_gate_class_only(self):self.assertEqual(k.classify_branch(Q(3),[Q(1,8),Q(1,4)]),'ANTISYMMETRIC_CLASS_MINIMUM_ONLY')
    def test_gate_straddling_preserved(self):self.assertEqual(k.classify_branch(Q(3),[Q(49,100),Q(51,100)]),'GLOBAL_PROJECTION_GATE_NUMERICALLY_UNRESOLVED')
    def test_no_branch_for_convex_interaction(self):
        with self.assertRaises(ValueError):k.classify_branch(Q(2),[Q(1),Q(2)])
    def test_uniform_at_center_critical(self):self.assertEqual(k.half_mean_state(Q(3),Q(2)),'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM')
    def test_nonuniform_at_projection_gate(self):self.assertEqual(k.half_mean_state(Q(3),Q(1,2)),'TWO_REFLECTED_GLOBAL_FUNDAMENTALS_IDENTIFIED_IMPLICITLY')
    def test_low_stiffness_not_promoted(self):self.assertEqual(k.half_mean_state(Q(3),Q(1,4)),'BELOW_REFLECTION_GATE_GENERAL_GLOBAL_SHAPE_UNRESOLVED')
    def test_other_mean_refused(self):
        with self.assertRaises(ValueError):k.half_mean_state(Q(3),Q(1),Q(1,3))
    def test_zero_stiffness_refused(self):
        with self.assertRaises(ValueError):k.half_mean_state(Q(3),Q(0))
    def test_entropy_quadratic_coefficient(self):self.assertEqual(Q(comb(2,1),2*1*(2*1-1)),1)
    def test_entropy_quartic_mean_coefficient(self):self.assertEqual(Q(comb(4,2),4*3),Q(1,2))
    def test_quartic_reflection_identity(self):
        for v,z in [(Q(1,16),Q(1,8)),(Q(-1,16),Q(1,8)),(Q(1,8),Q(0))]:self.assertEqual(((v+z)**4+(v-z)**4)/2-z**4,v**4+6*v*v*z*z)
    def test_positive_higher_pair_coefficients(self):
        for n in range(2,20):self.assertTrue(all(comb(2*n,2*j)>0 for j in range(1,n+1)))
    def test_even_mode_projection_can_raise_energy(self):self.assertLess(k.cosine_energy(Q(3),Q(1,4),Q(1,16))[1],0)
    def test_gate_even_mode_strictly_reduces_energy(self):self.assertGreater(k.cosine_energy(Q(3),Q(1,2),Q(1,16))[0],0)
    def test_weak_interaction_sharpness_control(self):self.assertLess(k.cosine_energy(Q(201,100),Q(1,400),Q(1,16))[1],0)
    def test_series_closed_form_containment(self):
        for w,b,e in [(Q(3),Q(1,4),Q(1,16)),(Q(201,100),Q(1,200),Q(1,64)),(Q(6),Q(4),Q(1,256))]:
            lo,hi=k.cosine_energy(w,b,e);v=a.independent_cosine_energy(w,b,e,self.p);self.assertTrue(lo<=v.lo<=v.hi<=hi)
    def test_quartic_projection_lower(self):
        w,b,e=Q(3),Q(1,2),Q(1,16);lo,hi=k.cosine_energy(w,b,e);bound=(b-(w-2)/2)*e*e+e**4/2;self.assertLessEqual(bound,lo)
    def test_interval_log_identity(self):
        v=a.logarithm(a.I(1),64);self.assertTrue(v.lo<=0<=v.hi)
    def test_invalid_probe_amplitude(self):
        with self.assertRaises(ValueError):k.cosine_energy(Q(3),Q(1),Q(1,2))
    def test_source_only_complete_cohorts(self):
        old,source=record.parents();self.assertEqual(len(old['cards']),42);self.assertEqual(sum(Q(v['mean'])==Q(1,2) for v in source['source_states']),70);self.assertTrue(all(Q(v['b'])>0 for v in source['source_states']));self.assertEqual(sum(c.get('numeric_energy_sign')=='INDETERMINATE' for c in old['cards']),6)
    def test_duplicate_json_refusal(self):
        with self.assertRaises(ValueError):record.decode('{"a":1,"a":2}')

if __name__=='__main__':unittest.main()
