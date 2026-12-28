"""T1 exact identities and T2 authored fields, without empirical claims."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import model

S=[0,0,0,10,-15,6]
def value(p,t): return sum((Q(x)*t**i for i,x in enumerate(p)),Q(0))
def derivative(p): return [i*x for i,x in enumerate(p)][1:]


class Geometry(unittest.TestCase):
    def test_endpoint_compositions(self):
        self.assertEqual((value(S,Q(0)),value(S,Q(1))),(0,1))
    def test_reflection_polynomial(self):
        reflected=[sum(S[i]*comb(i,j)*(-1)**j for i in range(j,len(S))) for j in range(len(S))]
        self.assertEqual([reflected[i]+S[i] for i in range(len(S))],[1,0,0,0,0,0])
    def test_positive_derivative_factor(self):
        self.assertEqual(derivative(S),[0,0,30,-60,30])
    def test_second_endpoint_smoothness(self):
        for p in [derivative(S),derivative(derivative(S))]:
            self.assertEqual((value(p,Q(0)),value(p,Q(1))),(0,0))
    def test_mean_of_transition(self):
        self.assertEqual(sum(Q(x,i+1) for i,x in enumerate(S)),Q(1,2))
    def test_gradient_integral(self):
        self.assertEqual(Q(model.geometry_card()['integral_Sprime_squared']),Q(10,7))
    def test_exact_inventory_with_unequal_plateaus(self):
        for a,m in [(Q(1,10),Q(1,5)),(Q(1,10),Q(3,4)),(Q(1,4),Q(1,2))]:
            alpha=(1-a-m)/(1-2*a); tau=min(alpha,1-alpha)/4
            left,right=alpha-tau/2,1-alpha-tau/2
            self.assertGreater(min(left,right),0)
            self.assertEqual(a*left+(1-a)*right+tau/2,m)
    def test_stiffness_width_scaling(self):
        for tau in [Q(1,8),Q(1,32),Q(1,128)]:
            b=tau*tau; d=Q(3,5); barrier=Q(2,3)
            self.assertEqual(barrier*tau+Q(5,63)*b*d*d/tau,tau*(barrier+Q(5,63)*d*d))


class Marginality(unittest.TestCase):
    def test_critical_amplitude_domain(self):
        for a in [Q(0),Q(-1,8),Q(1,3)]:
            with self.assertRaises(ValueError): model.critical(a)
    def test_critical_quartic_lower_bound(self):
        for a in [Q(1,16),Q(1,8),Q(1,4)]:
            r=model.critical(a); low,high=map(Q,r['energy_interval'])
            self.assertGreater(low,a**4/2); self.assertGreater(high,low)
    def test_cubic_two_mode_moment(self):
        for sign in [-1,1]:
            p={-1:Q(1,2),1:Q(1,2),-2:Q(sign,2),2:Q(sign,2)}; cube=Q(0)
            for i,x in p.items():
                for j,y in p.items():
                    cube+=x*y*p.get(-i-j,0)
            self.assertEqual(cube,Q(3*sign,4))
    def test_offcenter_zero_curvature_has_cubic_witness(self):
        for m in [Q(1,4),Q(3,4)]:
            w=1/(2*m*(1-m)); self.assertEqual(1/(m*(1-m))-2*w,0)
            f3=(2*m-1)/(m*m*(1-m)**2); sign=1 if f3<0 else -1
            self.assertLess(sign*f3/8,0)
    def test_zero_stiffness_has_no_H1_quadratic_coercivity(self):
        a=Q(1,8); gradient_norm=a*a/2
        bounds=[Q(model.critical(a/n)['energy_interval'][1])/gradient_norm for n in [1,2,4,8]]
        self.assertTrue(all(y<x for x,y in zip(bounds,bounds[1:])))
        self.assertLess(bounds[-1],bounds[0]/1000)


if __name__=='__main__': unittest.main()
