"""Admissibility,energy identities,global/local distinctions and strict records."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(HERE))
import trial_records as record
import trial_math as primary
import trial_audit as audit

def source(w,b,m,global_status='NOT_DETERMINED'):
    w,b,m=map(Q,[w,b,m]);h=1/(m*(1-m))-2*w+b
    return {'case_id':'toy','w':str(w),'b':str(b),'mean':str(m),'global_status':global_status,
            'first_hessian':str(h),'parent_linear_status':'GROWING' if h<0 else 'DECAYING' if h>0 else 'MARGINAL'}

def classify(w,b,m,global_status='NOT_DETERMINED'):
    w,b,m=map(Q,[w,b,m]);trials=[primary.ramp_trial(0,i,w,b,m) for i in range(8)]
    return primary.classify(source(w,b,m,global_status),trials),trials

class CompetitorTests(unittest.TestCase):
    def test_01_potential_symmetry(self):self.assertEqual(primary.potential(Q(3),Q(1,10)),primary.potential(Q(3),Q(9,10)))
    def test_02_potential_nesting(self):
        for c in [Q(1,1000),Q(1,10),Q(1,2),Q(99,100)]:audit.enclosed(primary.strings(primary.potential(Q(3),c)),audit.potential(Q(3),c))
    def test_03_integral_identity(self):
        for l in primary.PAIRS:audit.enclosed(primary.pair_card(Q(3),l)['ramp_excess_interval'],audit.pair_integral(Q(3),l))
    def test_04_pi_nesting(self):
        a,b=primary.elementary.pi_bounds();c,d=audit.pi_interval();self.assertLessEqual(a,c);self.assertLessEqual(d,b)
    def test_05_gradient_positive(self):self.assertGreater(primary.gradient(Q(1,100),Q(1,10))[0],0)
    def test_06_root_exact(self):self.assertEqual(primary.root(Q(9,16)),(Q(3,4),Q(3,4)))
    def test_07_root_irrational(self):
        a,b=primary.root(Q(2));self.assertLess(a*a,2);self.assertGreater(b*b,2);self.assertEqual(b-a,Q(1,2**80))
    def test_08_minimum_cap_nonpositive_a(self):self.assertEqual(primary.width_minimum(Q(-1),Q(1),Q(1))[2],0)
    def test_09_minimum_cap_large_g(self):self.assertEqual(primary.width_minimum(Q(1),Q(4),Q(1))[0],'AT_CAP')
    def test_10_minimum_interior(self):self.assertEqual(primary.width_minimum(Q(4),Q(1),Q(1)),('INTERIOR',['2','2'],Q(4)))
    def test_11_cap_equal_stationary(self):self.assertEqual(primary.width_minimum(Q(4),Q(1),Q(1,2))[0],'AT_CAP')
    def test_12_width_refusal(self):
        with self.assertRaises(ValueError):primary.width_minimum(Q(1),Q(0),Q(1))
    def test_13_inventory_endpoint_refusal(self):self.assertEqual(primary.ramp_trial(0,1,Q(3),Q(1),Q(1,100))['status'],'INELIGIBLE_INVENTORY')
    def test_14_inventory_outside_refusal(self):self.assertEqual(primary.ramp_trial(0,7,Q(3),Q(1),Q(1,10))['status'],'INELIGIBLE_INVENTORY')
    def test_15_exact_mass_at_cap(self):
        l,m=Q(1,20),Q(3,20);h=1-l;d=h-l;tau=2*(m-l)/d;L=(h-m)/d-tau/2;R=(m-l)/d-tau/2
        self.assertEqual(R,0);self.assertEqual(L*l+tau/2+R*h,m);self.assertEqual(L+tau+R,1)
    def test_16_trial_width(self):
        r=primary.ramp_trial(0,2,Q(3),Q(1,100),Q(3,20));self.assertGreater(Q(r['width']),0);self.assertLessEqual(Q(r['width']),Q(r['width_cap']))
    def test_17_lower_energy_field(self):self.assertEqual(primary.ramp_trial(0,2,Q(3),Q(1,100),Q(3,20))['status'],'LOWER_ENERGY')
    def test_18_convex_family_nonlower(self):self.assertEqual(primary.ramp_trial(0,2,Q(0),Q(1),Q(3,20))['status'],'NONLOWER_WITHIN_FAMILY')
    def test_19_mode_witness(self):
        r=primary.negative_mode(Q(3),Q(1,100),Q(1,2));self.assertLess(Q(r['energy_change_interval'][1]),0)
    def test_20_near_threshold_mode_halving(self):self.assertGreater(primary.negative_mode(Q(201,100),Q(1,100),Q(1,2))['halvings'],0)
    def test_21_no_mode_at_marginality(self):self.assertIsNone(primary.negative_mode(Q(3),Q(2),Q(1,2)))
    def test_22_no_mode_when_stable(self):self.assertIsNone(primary.negative_mode(Q(3),Q(1),Q(1,10)))
    def test_23_local_not_global(self):self.assertEqual(classify(3,Q(1,100),Q(3,20))[0]['status'],'UNIFORM_STRICT_LOCAL_NOT_GLOBAL')
    def test_24_unstable_not_global(self):self.assertEqual(classify(3,Q(1,100),Q(1,2))[0]['status'],'UNIFORM_UNSTABLE_NOT_GLOBAL')
    def test_25_parent_global_retained(self):self.assertEqual(classify(3,2,Q(1,2),'UNIFORM_UNIQUE_GLOBAL_MINIMUM')[0]['status'],'UNIFORM_UNIQUE_GLOBAL_MINIMUM')
    def test_26_family_failure_not_global_promotion(self):self.assertEqual(classify(3,1,Q(1,5))[0]['status'],'UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED')
    def test_27_reflected_trials(self):
        a=primary.ramp_trial(0,2,Q(3),Q(1,100),Q(3,20));b=primary.ramp_trial(0,2,Q(3),Q(1,100),Q(17,20));self.assertEqual(a,b)
    def test_28_independence_guard(self):
        with self.assertRaises(AssertionError):audit.independent_process()
    def test_29_exclusive_records(self):
        with tempfile.TemporaryDirectory(prefix='competitor-unit-') as d:
            p=Path(d)/'r.json';record.write(p,{'test':1})
            with self.assertRaises(FileExistsError):record.write(p,{'test':2})
            p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):record.load(p)
    def test_30_compressed_logical_payload(self):
        with tempfile.TemporaryDirectory(prefix='competitor-gzip-unit-') as d:
            p=Path(d)/'t.json.gz';raw=record.encoded([{'trial':1}]);record.write_trials(p,raw);self.assertEqual(record.read_trials(p),(raw,[{'trial':1}]))

if __name__=='__main__':unittest.main()
