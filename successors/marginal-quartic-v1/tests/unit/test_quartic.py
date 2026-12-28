"""T1 exact moment identities and T2 authored fields;no source-cohort execution."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
STAGE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(STAGE))
import quartic_model as model
import quartic_audit as audit
import quartic_records as record

class QuarticControls(unittest.TestCase):
    def test_center_derivatives(self):
        self.assertEqual(model.derivative(Q(1,2),Q(2),2),0);self.assertEqual(model.derivative(Q(1,2),Q(2),3),0);self.assertEqual(model.derivative(Q(1,2),Q(2),4),32)
    def test_negative_quartic(self):self.assertLess(model.normal(Q(3,20),Q(4))[1]['reduced_quartic'],0)
    def test_positive_quartic(self):self.assertGreater(model.normal(Q(1,4),Q(3))[1]['reduced_quartic'],0)
    def test_nonpositive_marginality(self):self.assertEqual(model.normal(Q(1,2),Q(2)),(0,None))
    def test_exact_zero_quartic(self):self.assertEqual(model.normal(Q(1,4),Q(184,63))[1]['reduced_quartic'],0)
    def test_negative_finite_witness(self):
        m,w=Q(3,20),Q(4);b,card=model.normal(m,w);trial=model.finite_trial(m,w,b,card['second_harmonic_coefficient'],60)
        audit.trial_check(record.pack(trial),m,w,b,card['second_harmonic_coefficient'],60)
    def test_reflection(self):
        b,left=model.normal(Q(3,20),Q(4));other,right=model.normal(Q(17,20),Q(4));self.assertEqual(b,other);self.assertEqual(left['reduced_quartic'],right['reduced_quartic']);self.assertEqual(left['second_harmonic_coefficient'],-right['second_harmonic_coefficient'])
    def test_cubic_moment_identity(self):self.assertEqual(model.moment(Q(2),Q(3),3),Q(3,4)*4*3)
    def test_quartic_moment_identity(self):self.assertEqual(audit.moment(Q(2),Q(3),4),Q(3,8)*(16+81)+Q(3,2)*4*9)
    def test_complement_tail(self):
        b=Q(8,51)
        for n in range(2,30):self.assertGreaterEqual(b*(n*n-1),3*b)
    def test_square_completion(self):
        b,c=model.normal(Q(3,20),Q(4));third,fourth=c['third_derivative'],c['fourth_derivative'];ds=c['second_harmonic_coefficient']
        for d in map(Q,[-10,0,10]):self.assertEqual(fourth/64+third*d/8+3*b*d*d/4,c['reduced_quartic']+3*b*(d-ds)**2/4)
    def test_domain_rejection(self):
        with self.assertRaises(AssertionError):model.energy(Q(1,4),Q(3),Q(1),Q(1,2),Q(0))
    def test_forged_trial_rejected(self):
        m,w=Q(3,20),Q(4);b,c=model.normal(m,w);trial=record.pack(model.finite_trial(m,w,b,c['second_harmonic_coefficient'],60));trial['energy_interval']=['0','0']
        with self.assertRaises(AssertionError):audit.trial_check(trial,m,w,b,c['second_harmonic_coefficient'],60)
    def test_wrong_root_rejected(self):
        locus=record.pack(model.locus(Q(3),80));locus['q_interval']=['1/5','1/5']
        with self.assertRaises(AssertionError):audit.root_check(locus,Q(3),80)

def moment_case(n,t):
    def run(self):self.assertEqual(model.moment(Q(1,100),t,n),audit.moment(Q(1,100),t,n))
    return run
for i,(n,t) in enumerate((n,t) for n in range(2,8) for t in [Q(-1,1000),Q(1,1000)]):setattr(QuarticControls,'test_moment_'+str(i).zfill(2),moment_case(n,t))
def root_case(w):
    def run(self):audit.root_check(record.pack(model.locus(w,80)),w,80)
    return run
for i,w in enumerate([Q(5,2),Q(3),Q(4),Q(6)]):setattr(QuarticControls,'test_locus_'+str(i),root_case(w))
if __name__=='__main__':unittest.main()
