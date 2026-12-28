"""T2 authored LP/duality/exponential controls, never measured source outcomes."""
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import model
import record
from simplex import Tableau
P={'basis_bits':44,'coefficient_absolute_error_bound':'1/4398046511104','dual_mixing_fraction':'1/16777216','maximum_optimum_gap_V':'1/10000000'}
T=[Q(i,4) for i in range(9)]
def example(taus=(Q(1),)):
    z=model.coefficients(T,taus,44); y=[Q(3)+Q(row[0],2**44)/100 for row in z]
    return z,y

class Spectrum(unittest.TestCase):
    def test_lp_bounded_vertex(self):
        lp=Tableau([[1,1],[1,0],[0,1]],[4,2,3],[3,2]); x,_,_=lp.solve()
        self.assertAlmostEqual(x[0],2); self.assertAlmostEqual(x[1],2)
    def test_lp_phase_one(self):
        x,_,_=Tableau([[-1],[1]],[-1,2],[1]).solve(); self.assertAlmostEqual(x[0],2)
    def test_lp_infeasible(self):
        with self.assertRaises(ValueError): Tableau([[1],[-1]],[0,-1],[1]).solve()
    def test_lp_unbounded(self):
        with self.assertRaises(ValueError): Tableau([[-1]],[0],[1]).solve()
    def test_exact_elimination(self):
        self.assertEqual(model.solve_exact([[2,1],[1,-1]],[5,1]),[Q(2),Q(1)])
    def test_singular_elimination(self):
        with self.assertRaises(ValueError): model.solve_exact([[1,1],[2,2]],[1,2])
    def test_positive_mode_small_error(self):
        z,y=example(); f=model.fit(z,y,Q(0),P)
        self.assertLess(f['minimum_uniform_error_bounds_V'][1],Q(1,10**10)); self.assertGreaterEqual(min(f['amplitudes_V']),0)
    def test_constant_curve_has_zero_amplitude_witness(self):
        z,_=example(); f=model.fit(z,[Q(3)]*len(T),Q(0),P)
        self.assertEqual(f['minimum_uniform_error_bounds_V'],[0,0])
    def test_increasing_curve_requires_error(self):
        z,_=example(); f=model.fit(z,[Q(3)+t/100 for t in T],Q(1,100),P)
        self.assertEqual(f['minimum_uniform_error_bounds_V'][0],Q(1,100))
        self.assertLess(f['gap_V'],Q(1,10**7))
    def test_negative_oriented_intercept_allowed(self):
        z,y=example(); f=model.fit(z,[v-7 for v in y],Q(0),P)
        self.assertEqual(f['anchor_last_oriented_V'],y[-1]-7)
    def test_full_point_spike_retained(self):
        z,y=example(); y[4]+=Q(1,10); f=model.fit(z,y,Q(0),P)
        self.assertGreater(f['minimum_uniform_error_bounds_V'][0],Q(1,100))
    def test_nested_upper_retains_coarse_primal(self):
        z,y=example(); a=model.fit(z,y,Q(0),P); zz=model.coefficients(T,[Q(1),Q(2)],44)
        b=model.fit(zz,y,Q(0),P,([a['amplitudes_V'][0],Q(0)],a['offset_relative_to_last_oriented_V']))
        self.assertLessEqual(b['minimum_uniform_error_bounds_V'][1],a['minimum_uniform_error_bounds_V'][1])
    def test_sparse_dual_zero_sum(self):
        z,y=example(); y[4]+=Q(1,10); f=model.fit(z,y,Q(0),P)
        self.assertEqual(sum(v for _,v in f['robust_dual_weights']),0)
        self.assertLessEqual(sum(abs(v) for _,v in f['robust_dual_weights']),1)
    def test_all_robust_moments_nonpositive(self):
        z,y=example((Q(1),Q(4))); f=model.fit(z,y,Q(0),P)
        self.assertTrue(all(v<=0 for v in f['robust_dual_moment_upper_bounds']))
    def test_exact_exponential_at_zero(self): self.assertEqual(audit.exp_bounds(Q(0)),(1,1))
    def test_rational_exponential_bounds(self):
        for x in [Q(1,100),Q(1,8),Q(1),Q(7),Q(63),Q(64),Q(100)]:
            lo,hi=audit.exp_bounds(x)
            with localcontext() as ctx:
                ctx.prec=80; v=Q((-(Decimal(x.numerator)/Decimal(x.denominator))).exp())
            self.assertLessEqual(lo,v); self.assertLessEqual(v,hi)
    def test_all_authored_coefficients_enclosed(self):
        z,_=example((Q(1,60),Q(1),Q(64))); eps=Q(P['coefficient_absolute_error_bound'])
        for t,row in zip(T,z,strict=True):
            for tau,v in zip([Q(1,60),Q(1),Q(64)],row,strict=True):
                lo,hi=audit.exp_bounds(t/tau); self.assertLessEqual(Q(v,2**44)-eps,lo); self.assertLessEqual(hi,Q(v,2**44)+eps)
    def test_flat_mode_has_no_robust_decay_margin(self):
        with self.assertRaises(ValueError): model.fit([[2**44] for _ in T],[Q(3)]*len(T),Q(0),P)
    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ValueError): record.decode(b'{"a":0,"a":1}')
    def test_sparse_duplicate_point_rejected(self):
        with self.assertRaises(ValueError): audit.weights([[0,'1'],[0,'-1']],9)

if __name__=='__main__': unittest.main()
