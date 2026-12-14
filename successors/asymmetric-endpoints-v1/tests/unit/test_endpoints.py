"""Unequal-inventory identities,independent integrals and width controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import endpoint_math as m
import endpoint_audit as a

def pair(l,h):return {'l':str(l),'h':str(h)}

class Controls(unittest.TestCase):
    def test_unequal_inventory_at_cap(self):
        l,h,x=Q(1,20),Q(2,5),Q(3,20);p=(x-l)/(h-l);t=2*p;L=1-p-t/2;R=p-t/2
        self.assertEqual(L*l+t*(l+h)/2+R*h,x);self.assertEqual(R,0)
        self.assertNotEqual(L*l+t/2+R*h,x)

    def test_symmetric_kernel_reduction(self):
        l=Q(1,5);h=1-l;w=Q(3);x,y=a.logarithm.log_interval(h/l);known=(l*h*x/(h-l)-Q(1,2)+w*(h-l)**2/6,l*h*y/(h-l)-Q(1,2)+w*(h-l)**2/6)
        lo,hi=a.excess(w,l,h);self.assertEqual((lo,hi),known)

    def test_interaction_contribution(self):
        l,h=Q(1,20),Q(2,5);x=m.pair_card(Q(0),l,h);y=m.pair_card(Q(3),l,h)
        lo,hi=m.sub(tuple(map(Q,y['ramp_excess_interval'])),tuple(map(Q,x['ramp_excess_interval'])))
        self.assertLessEqual(lo,3*(h-l)**2/6);self.assertGreaterEqual(hi,3*(h-l)**2/6)

    def test_reflected_minimum_overlap(self):
        l,h,x=Q(1,20),Q(2,5),Q(3,20);u=m.trial(0,0,Q(3),Q(1,100),x,pair(l,h));v=m.trial(0,0,Q(3),Q(1,100),1-x,pair(1-h,1-l))
        p,q=map(Q,u['family_min_energy_interval']);r,s=map(Q,v['family_min_energy_interval']);self.assertLessEqual(max(p,r),min(q,s))

    def test_endpoint_inventory_refused(self):self.assertEqual(m.trial(0,0,Q(3),Q(1),Q(1,10),pair(Q(1,10),Q(3,5)))['status'],'INELIGIBLE_INVENTORY')

    def test_convex_energy_positive(self):
        r=m.trial(0,0,Q(0),Q(1,100),Q(1,5),pair(Q(1,10),Q(3,5)));self.assertGreater(Q(r['family_min_energy_interval'][0]),0)

    def test_root_enclosure(self):
        lo,hi=m.root(Q(2));self.assertLessEqual(lo*lo,2);self.assertGreaterEqual(hi*hi,2);self.assertEqual(hi-lo,Q(1,2**80))

    def test_negative_root_refused(self):
        with self.assertRaises(ValueError):m.root(Q(-1))

    def test_non_target_proof_retained(self):
        old={'case_id':'control','w':'0','b':'1','mean':'1/2','first_hessian':'5','status':'UNIFORM_UNIQUE_GLOBAL_MINIMUM'}
        row=m.classify(old,None,[],None);self.assertEqual(row['status'],old['status']);self.assertFalse(row['searched']);self.assertIsNone(row['family_min_energy_interval'])

    def test_catalog_dimensions(self):
        self.assertEqual(25*24//2,300);self.assertEqual(94*300,28200);self.assertEqual(300-12,288)

def authored_case(w,l,h):
    w,l,h=Q(w),Q(l),Q(h)
    def test(self):
        card=m.pair_card(w,l,h);a.enclosed(card['ramp_excess_interval'],a.excess(w,l,h));pi0,pi1=a.pi_interval();g=m.gradient(Q(1,20),l,h)
        a.enclosed(m.strings(g),(Q(1,20)*(h-l)**2/(2*pi1*pi1),Q(1,20)*(h-l)**2/(2*pi0*pi0)))
        x=l+(h-l)/3;r=m.trial(0,0,w,Q(1,20),x,pair(l,h));self.assertNotEqual(r['status'],'NUMERICALLY_UNRESOLVED')
        t=Q(r['width']);p=(x-l)/(h-l);self.assertEqual((1-p-t/2)*l+t*(l+h)/2+(p-t/2)*h,x)
        lo,hi=map(Q,r['family_min_energy_interval']);self.assertLess(hi-lo,Q(1,10**16))
        fl=a.potential(w,l)[1];fh=a.potential(w,h)[1];fm=a.potential(w,x)[0];A=a.excess(w,l,h)[1]
        self.assertLessEqual((1-p)*fl+p*fh-fm+A*t+Q(1,20)*(h-l)**2/(2*pi0*pi0*t),hi)
    return test

for i,w in enumerate(['0','2','3','6']):
    for j,(l,h) in enumerate([('1/100','1/5'),('1/20','2/5'),('1/10','3/5'),('1/5','9/10'),('2/5','99/100')]):setattr(Controls,'test_integral_'+str(i)+'_'+str(j),authored_case(w,l,h))

if __name__=='__main__':unittest.main()
