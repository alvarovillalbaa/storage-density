"""Analytic moments,continuous-width supports and paired-shape controls."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import cosine_math as m
import cosine_audit as a

class Controls(unittest.TestCase):
    def test_entropy_against_independent_cosine_moments(self):
        l=Q(1,4);d=1-2*l;N=96
        total=sum((Q(comb(2*k,k),4**k)*d**(2*k)/(2*k*(2*k-1)) for k in range(1,N+1)),Q(0))
        lo,hi=a.log_audit.log_interval(Q(2));tail=d**(2*N+2)/(Q(2*N+2)*(2*N+1)*(1-d*d))
        independent=(total-hi,total-lo+tail);card=m.pair_card(Q(0),l)
        a.enclosed(card['ramp_mean_potential_interval'],independent)

    def test_center_limit_entropy(self):
        card=m.pair_card(Q(0),Q(1,2));lo,hi=map(Q,card['ramp_excess_interval']);self.assertLessEqual(lo,0);self.assertGreaterEqual(hi,0)

    def test_exact_gradient_card(self):self.assertEqual(m.gradient(Q(1,2),Q(1,4)),(Q(1,128),Q(1,128)))

    def test_same_width_cosine_gradient_larger(self):
        p0,p1=m.elementary.pi_bounds();self.assertGreater(p0*p0,8)
        self.assertGreater(m.gradient(Q(1),Q(1,4))[0],Q(1,4)/(2*p0*p0))

    def test_cap_inventory_with_zero_plateau(self):
        l=Q(1,20);h=1-l;mean=Q(3,20);p=(mean-l)/(h-l);width=2*p;left=1-p-width/2;right=p-width/2
        self.assertEqual(right,0);self.assertEqual(left*l+width/2+right*h,mean)

    def test_exact_interior_width_support(self):
        kind,root,lower=m.width_minimum(Q(1),Q(1,16),Q(1));self.assertEqual(kind,'INTERIOR');self.assertEqual(lower,Q(1,2))

    def test_width_cap_support(self):
        kind,root,lower=m.width_minimum(Q(1),Q(1),Q(1,2));self.assertEqual(kind,'AT_CAP');self.assertEqual(lower,Q(5,2))

    def test_inventory_refusal(self):self.assertEqual(m.ramp_trial(0,2,Q(3),Q(1),Q(1,20))['status'],'INELIGIBLE_INVENTORY')

    def test_reflected_inventory_same_energy(self):
        x=m.ramp_trial(0,2,Q(3),Q(1,100),Q(3,20));y=m.ramp_trial(0,2,Q(3),Q(1,100),Q(17,20));self.assertEqual(x['family_min_energy_interval'],y['family_min_energy_interval'])

    def test_existing_exclusion_cannot_be_retracted(self):
        mean=Q(3,20);h=1/(mean*(1-mean))-6+Q(1,100)
        old={'case_id':'control','w':'3','b':'1/100','mean':'3/20','first_hessian':str(h),'global_status':'NOT_DETERMINED','parent_linear_status':'DECAY'}
        row=m.classify(old,[{'pair_index':0,'status':'NONLOWER_WITHIN_FAMILY','family_min_energy_interval':['1','2']}],{'status':'UNIFORM_STRICT_LOCAL_NOT_GLOBAL'})
        self.assertEqual(row['status'],'UNIFORM_STRICT_LOCAL_NOT_GLOBAL');self.assertEqual(row['cosine_alone_status'],'UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED')

def card_case(w,l):
    def test(self):
        card=m.pair_card(Q(w),Q(l));a.enclosed(card['endpoint_potential_interval'],a.potential(Q(w),Q(l)));a.enclosed(card['ramp_excess_interval'],a.pair_integral(Q(w),Q(l)))
        trial=m.ramp_trial(0,m.PAIRS.index(Q(l)),Q(w),Q(1,20),Q(1,2));self.assertNotEqual(trial['status'],'NUMERICALLY_UNRESOLVED')
        low,high=map(Q,trial['family_min_energy_interval']);self.assertLessEqual(low,high);self.assertLess(high-low,Q(1,10**16))
    return test

# Include 1/4 only in the analytic moment test;the source endpoint set is unchanged.
for i,w in enumerate(['0','1','2','3','6']):
    for j,l in enumerate(['1/5','1/3','2/5','9/20']):setattr(Controls,'test_card_'+str(i)+'_'+str(j),card_case(w,l))

if __name__=='__main__':unittest.main()
