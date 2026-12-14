"""T1 symbolic identities and T2 authored fields;no source matrix execution."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import sys
import unittest
STAGE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(STAGE))
import sixth_model as model
import sixth_interval as I
import sixth_audit as audit
import sixth_records as record

def exact_parameters(m):
    q=m*(1-m);r=2*m-1;w=(7-22*q)/(12*q*(1-3*q));b=(1-4*q)/(6*q*(1-3*q));d=-(1-3*q)/(2*q*r);e=(1-3*q)**2/(8*q*q*(1-4*q));sixth=(1-9*q+29*q*q-31*q**3)/(192*q**5*(1-4*q))
    return q,w,b,d,e,sixth

def formal_energy(m,w,b,d,e,c2=Q(0),c4=Q(0)):
    # Dictionary (amplitude degree,cos(theta)degree),independent of primary Laurent moments.
    field={(1,1):Q(1),(2,0):-d,(2,2):2*d,(3,1):-3*e,(3,3):4*e,(4,0):-c2+c4,(4,2):2*c2-8*c4,(4,4):8*c4}
    power={(0,0):Q(1)};energy={}
    for n in range(1,7):
        result={}
        for (i,j),x in power.items():
            for (k,l),y in field.items():
                if i+k<=6:result[i+k,j+l]=result.get((i+k,j+l),Q(0))+x*y
        power=result
        if n<2:continue
        coefficient=Q(1,n*(n-1))*((Q(-1)**n)/m**(n-1)+1/(1-m)**(n-1))-(w if n==2 else 0)
        for (i,j),x in power.items():
            if j%2==0:energy[i]=energy.get(i,Q(0))+coefficient*x*Q(comb(j,j//2),2**j)
    modes=[(1,1,Q(1)),(2,2,d),(3,3,e),(4,2,c2),(4,4,c4)]
    for k,n,x in modes:
        for l,j,y in modes:
            if n==j and k+l<=6:energy[k+l]=energy.get(k+l,Q(0))+b*n*n*x*y/4
    return energy

class SixthControls(unittest.TestCase):
    def test_global_certificate(self):audit.global_proof(model.proof_card())
    def test_bad_Bernstein_rejected(self):
        proof=model.proof_card();proof['Bernstein_coefficients_on_t_equals_4q'][3]='0'
        with self.assertRaises(AssertionError):audit.global_proof(proof)
    def test_outward_rounding(self):
        value=(Q(-1,3),Q(2,7));lo,hi=I.rounded(value,16);self.assertTrue(lo<=value[0]<=value[1]<=hi);self.assertLess(value[0]-lo,Q(1,2**16));self.assertLess(hi-value[1],Q(1,2**16))
    def test_zero_stiffness_excluded(self):
        with self.assertRaises(AssertionError):model.coefficients(I.point(Q(1,4)),I.point(Q(1,2)),Q(2))
    def test_third_harmonic_lowers_coefficient(self):
        m=Q(1,4);q,w,b,d,e,sixth=exact_parameters(m);without=formal_energy(m,w,b,d,Q(0))[6];self.assertGreater(without,sixth);self.assertEqual(without-sixth,2*b*e*e)
    def test_reflection(self):
        left=exact_parameters(Q(1,4));right=exact_parameters(Q(3,4));self.assertEqual(left[:3],right[:3]);self.assertEqual(left[3],-right[3]);self.assertEqual(left[4:],right[4:])
    def test_finite_lower_field(self):self.finite(Q(1,4))
    def test_finite_upper_field(self):self.finite(Q(3,4))
    def finite(self,m):
        q,w,b,d,e,sixth=exact_parameters(m);a=Q(1,10000);t=d*a*a;v=e*a**3
        primary=model.energy(I.point(m),w,I.point(b),I.point(a),I.point(t),I.point(v));checked=audit.energy((m,m),w,(b,b),(a,a),(t,t),(v,v))
        audit.outer(record.pack(primary['energy_interval']),checked);self.assertGreater(primary['energy_interval'][0],0)

def normal_case(m):
    def run(self):
        q,w,b,d,e,sixth=exact_parameters(m);self.assertGreater(b,0);self.assertGreater(sixth,0)
        for c2,c4 in [(Q(0),Q(0)),(Q(3),Q(-2))]:
            polynomial=formal_energy(m,w,b,d,e,c2,c4);self.assertEqual(polynomial.get(2,0),0);self.assertEqual(polynomial.get(4,0),0);self.assertEqual(polynomial[6],sixth)
        card=model.coefficients(I.point(q),I.point(m),w);audit.outer(record.pack(card['sixth_interval']),(sixth,sixth))
    return run
for i,m in enumerate(map(Q,['1/8','1/5','1/4','1/3','2/5','3/5','2/3','3/4','4/5','7/8'])):setattr(SixthControls,'test_normal_'+str(i),normal_case(m))
def moment_case(n):
    def run(self):
        a,t,v=Q(1,100),Q(-1,1000),Q(1,10000);self.assertEqual(model.moments(I.point(a),I.point(t),I.point(v),n)[n-1],audit.moments((a,a),(t,t),(v,v),n)[n-1])
    return run
for n in range(2,10):setattr(SixthControls,'test_moment_'+str(n),moment_case(n))
def bernstein_case(q):
    def run(self):
        t=4*q;value=sum(b*comb(3,i)*t**i*(1-t)**(3-i) for i,b in enumerate(map(Q,['1','1/4','5/48','5/64'])));self.assertEqual(value,1-9*q+29*q*q-31*q**3);self.assertGreaterEqual(value,Q(5,64))
    return run
for i,q in enumerate(map(Q,['1/100','1/10','1/5','6/25'])):setattr(SixthControls,'test_Bernstein_'+str(i),bernstein_case(q))
if __name__=='__main__':unittest.main()
